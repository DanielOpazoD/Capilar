import Foundation
import CoreML

// Recorte de 2,2 diámetros orientado hacia la punta. La red está
// condicionada al dedo propuesto por geometría. Nunca busca otro dedo.
final class PadNet: @unchecked Sendable {
  static let shared = try? PadNet()
  private let model:MLModel
  private let lock=NSLock()
  private init() throws {
    let settings=MLModelConfiguration()
    settings.computeUnits = .cpuOnly
    if let compiled = Bundle.main.url(forResource:"Pad",withExtension:"mlmodelc") {
      model=try MLModel(contentsOf:compiled,configuration:settings)
      return
    }
    guard let url=Bundle.main.url(forResource:"Pad",withExtension:"mlmodel") else {
      throw Problem("Falta la red de pulpejo.")
    }
    let compiled=try MLModel.compileModel(at:url)
    defer {try? FileManager.default.removeItem(at:compiled)}
    model=try MLModel(contentsOf:compiled,configuration:settings)
  }
  struct Mask {
    let probability:[Float]
    subscript(_ x:Int,_ y:Int)->Float {probability[32*y+x]}
    var core:Double {
      var hit=0,total=0
      for j in 12...19 {for i in 12...19 where hypot(Double(i)-15.5,Double(j)-15.5)<3.6 {
        total+=1
        if self[i,j]>0.65 {hit+=1}
      }}
      return Double(hit)/Double(total)
    }
    var exposed:Bool {
      let pixels=probability.filter{$0>0.5}.count
      return (105...330).contains(pixels) && core>=0.90 &&
        [12,19].allSatisfy{x in [12,19].allSatisfy{y in self[x,y]>0.50}}
    }
    func band(_ y:Int)->(Int,Int)? {
      guard self[15,y]>0.6,self[16,y]>0.6 else {return nil}
      var l=15,r=16
      while l>0 && self[l-1,y]>0.6 {l-=1}
      while r<31 && self[r+1,y]>0.6 {r+=1}
      guard l>1,r<30,r-l>=6,r-l<=20 else {return nil}
      return (l,r)
    }
  }
  func infer(_ bytes:[UInt8],width:Int,height:Int,channels:Int,
             center:CGPoint,diameter:Double,s:Double,c:Double) throws ->Mask {
    try Task.checkCancellation()
    let rgb=try MLMultiArray(shape:[1,3,32,32],dataType:.float32)
    let p=rgb.dataPointer.assumingMemoryBound(to:Float.self)
    let stride=rgb.strides.map{$0.intValue}
    for y in 0..<32 {
      for x in 0..<32 {
        let u=(Double(x)-15.5)*diameter*(2.2/32),v=(Double(y)-15.5)*diameter*(2.2/32)
        let fx=center.x+c*u+s*v,fy=center.y-s*u+c*v
        let i=min(width-1,max(0,Int(fx.rounded()))),j=min(height-1,max(0,Int(fy.rounded())))
        let offset=(j*width+i)*channels
        for k in 0..<3 {
          p[k*stride[1]+y*stride[2]+x*stride[3]]=Float(bytes[offset+k])/255
        }
      }
    }
    let input=try MLDictionaryFeatureProvider(dictionary:["image":rgb])
    lock.lock()
    defer {lock.unlock()}
    let prediction=try model.prediction(from:input)
    guard let out=prediction.featureValue(for:"pad")?.multiArrayValue,out.count==1024 else {
      throw Problem("Máscara de pulpejo incompleta.")
    }
    return Mask(probability:(0..<1024).map{out[$0].floatValue})
  }
}

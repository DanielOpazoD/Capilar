import AVFoundation
import Foundation
#if os(iOS)
import XCTest
@testable import Capilar
#endif

enum StudyTest {
  typealias R = RegionalCapture
  typealias S = RegionalStudy
  typealias V = RegionalReference
  static let n = 252
  static let marks = [13,35,76,109,157,194,236]
  static let settings = R.Settings(exposureSeconds:1/60,iso:80,redGain:2,greenGain:1,
                                  blueGain:1.8,lens:0.7,exposureLocked:true,
                                  focusLocked:true,whiteBalanceLocked:true)
  static let amplitudes = [16.0,16.0,10.0,10.0,8.0,8.0,7.0]
  static let tests = ["estable12","estable2","sesgo","deriva","movimiento","permuta",
                      "relevo","iguales","plano"]

  enum ErrorCase: Error { case check(String) }
  static func check(_ value:Bool,_ label:String) throws {
    if !value { throw ErrorCase.check(label) }
  }

  // Código temporal deliberadamente distinto por zona. No usa datos del códec.
  static func truth(_ t:Double, _ mode:String) -> [Double] {
    var result:[Double] = []
    for k in 0..<7 {
      let j = mode == "iguales" ? 0 : k
      let f = Double(1 + j/2)/3.2
      let phase = Double(j%2)*Double.pi/2
      let value = 136 + amplitudes[j]*sin(2*Double.pi*f*t + phase) + 3*sin(0.6*t)
      result.append(mode == "plano" ? 136:value)
    }
    return result
  }

  static func source(_ mode:String) -> V.Source {
    let jitter = [0.0,-4300,7700,-6000,1800,5200,0]
    let pulses = marks.enumerated().map { k,i -> Int64 in
      let t = (Double(i)-0.5)*1e6/30 + jitter[k]
      return Int64((234000+1.004*t).rounded())
    }
    let rows = (0...2200).map { i -> V.Source.Row in
      let t = (Double(i*4000)-234000)/1_004_000
      return V.Source.Row(us:Int64(i*4000),green:truth(t,mode))
    }
    let bounds = V.Source.Bounds(greenCodes:Array(repeating:0.15,count:7),timingUS:1000)
    return V.Source(schema:"capilar-green-268",origin:"synthetic",calibrated:true,
                    pulseUS:pulses,frames:rows,uncertainty:bounds)
  }

  static func camera(_ i:Int,_ mode:String) -> [Double] {
    let time = Double(i)/30
    var signal = truth(time,mode)
    if mode == "sesgo" { signal = signal.map { $0+8 } }
    if mode == "deriva" { signal = signal.map { $0+8*cos(Double.pi*time) } }
    if mode == "permuta" || (mode == "relevo" && i>=124) {
      signal.swapAt(0,5)
    }
    return signal
  }

  static func beacon(_ i:Int) -> Double {
    marks.contains { (0..<5).contains(i-$0) } ? 206:44
  }

  static func fixture(_ mode:String) throws -> R.Report {
    let frames = (0..<n).map { i -> R.Frame in
      let colors = camera(i,mode).map {
        R.Color(r:160,g:$0,b:90,redHigh:0,greenHigh:0,greenLow:0)
      }
      return R.Frame(us:Int64((Double(i)*1e6/30).rounded()),colors:colors,settings:settings,
                     beaconGreen:beacon(i))
    }
    return try R.compare(frames,frames,width:1080,height:1920,bitrate:12_000_000,drops:0)
  }

  static func controls() throws {
    func one(_ a:Double,_ b:Double,_ x:Double,_ lo:Double,_ hi:Double) -> S.ErrorSummary {
      var e = S.Errors()
      e.add(a,b,x,lo,hi)
      return e.summary()
    }
    let high = one(5,7,2,1,3), low = one(-5,-7,-2,-3,-1)
    for x in [high,low] {
      try check(x.shared==3 && x.sharedMin==2 && x.sharedMax==4 &&
                x.created==2 && x.removed==0 && x.worsened==1,"Error reforzado")
    }
    let cross = one(-2,3,0,-1,1)
    try check(cross.shared==0 && cross.removed==2 && cross.created==3 && cross.uncertain==1,
              "Cruza la referencia")
    let hidden = one(5,5,0,-1,1)
    try check(hidden.unchanged==1 && hidden.sharedMin==4 && hidden.codec==0,"Mismo error")
    let cancel = one(5,0,0,-1,1)
    try check(cancel.shared==0 && cancel.improved==1 && cancel.removed==5,"Compensación")
    let q = one(-1,1,0,-2,2)
    try check(q.sharedMax==1 && q.sharedMin==0 && q.uncertain==1,"Rango de referencia")

    // Propiedades de la descomposición para 343 ternas con signos variados.
    for i in -3...3 {
      for j in -3...3 {
        for k in -3...3 {
          let d = Double(i), c = Double(j), x = Double(k)
          let y = one(d,c,x,x-0.5,x+0.5)
          try check(y.direct == y.shared+y.removed && y.decoded == y.shared+y.created &&
                    y.codec == y.removed+y.created,"Identidad de errores")
          for ref in [x-0.5,x-0.25,x,x+0.25,x+0.5] {
            let error = (abs(d-ref)+abs(c-ref)-abs(c-d))/2
            try check(y.sharedMin<=error && error<=y.sharedMax,"Envolvente de referencia")
          }
        }
      }
    }
    let frames = try fixture("estable12")
    var x = source("estable12")
    let clean = try S.inspect(frames,x).1!
    try check(clean.consistency=="aligned" && clean.first.assignment==Array(0..<7),"Correspondencia")
    try check(clean.support == nil,"Archivo anterior sin núcleo")
    for i in 0..<6 {
      for j in (i+1)..<7 {
        var source = x
        for index in source.frames.indices { source.frames[index].green.swapAt(i,j) }
        let perm = try S.inspect(frames,source).1!
        var expected = Array(0..<7)
        expected.swapAt(i,j)
        try check(perm.consistency=="permuted" && perm.first.assignment==expected &&
                  perm.second.assignment==expected,"Control de 21 intercambios")
      }
    }
    let swap = try S.inspect(fixture("permuta"),x).1!
    try check(swap.consistency=="permuted" && swap.first.assignment == [5,1,2,3,4,0,6],"Permuta")
    let mixed = try R.compare(frames.direct,fixture("permuta").decoded,width:1080,height:1920,
                              bitrate:12_000_000,drops:0)
    try check(try S.inspect(mixed,x).1?.consistency=="uncertain","Discordancia entre las dos vías")
    let change = try S.inspect(fixture("relevo"),x).1!
    try check(change.consistency=="changed","Sustitución")
    let same = try S.inspect(fixture("iguales"),source("iguales")).1!
    try check(same.consistency=="uncertain" && same.first.assignment == nil,"No identificable")
    let flat = try S.inspect(fixture("plano"),source("plano")).1!
    try check(flat.consistency=="uncertain","Plana")
    x.uncertainty = .init(greenCodes:Array(repeating:7,count:7),timingUS:1000)
    let wide = try S.inspect(frames,x).1!
    try check(wide.consistency=="uncertain" && wide.changes.sharedMin<=clean.changes.sharedMin &&
              wide.changes.sharedMax>=clean.changes.sharedMax,"Cota amplia")
    x.uncertainty = nil
    try check(try S.inspect(frames,x).1?.uncertainty=="clockOnly","Sin cota de instrumento")
    for array in [[0.0],[Double](repeating:-1,count:7),[Double](repeating:180,count:7)] {
      x.uncertainty = .init(greenCodes:array,timingUS:0)
      do { _ = try S.inspect(frames,x); throw ErrorCase.check("Cota inválida") }
      catch V.Failure.format { }
    }
    x.uncertainty = .init(greenCodes:Array(repeating:1,count:7),timingUS:-1)
    do { _ = try S.inspect(frames,x); throw ErrorCase.check("Tiempo inválido") }
    catch V.Failure.format { }
    x.uncertainty = nil
    x.schema = "capilar-clock-268"
    x.calibrated = false
    x.origin = "display"
    x.frames = []
    try check(try S.inspect(frames,x).1 == nil,"Pantalla sin referencia")
    // Los datos crudos no deben cambiar al hacer el análisis.
    let e = JSONEncoder()
    e.outputFormatting = [.sortedKeys]
    let before = try e.encode(frames)
    _ = try S.inspect(frames,source("estable12"))
    try check(try e.encode(frames)==before,"Mutación de señales")
    let direct = frames.direct.map { f -> R.Frame in
      var row = f
      row.coreGreen = f.colors.map { Optional($0.g) }
      return row
    }
    let saved = try R.resolveStudy(direct,width:1080,height:1920,drops:2) {
      throw R.Failure.overloaded
    }
    guard case .directOnly(let record) = saved else { throw ErrorCase.check("Se perdió la señal") }
    try check(record.cameraDrops==2 && record.direct.count==direct.count,"Señal directa incompleta")
    let recordJSON = try e.encode(record)
    try check((try? JSONDecoder().decode(R.Report.self,from:recordJSON))==nil,"Par incompatible")
    do {
      _ = try R.resolveStudy(direct,width:1080,height:1920,drops:0) { throw R.Failure.closed }
      throw ErrorCase.check("No debe rescatar una cancelación")
    } catch R.Failure.closed { }
    do {
      _ = try R.resolveStudy(frames.direct,width:1080,height:1920,drops:0) { throw R.Failure.incomplete }
      throw ErrorCase.check("No debe cambiar el comportamiento previo")
    } catch R.Failure.incomplete { }
    for item in [S.Observation.reference(clean),S.Observation.pair(S.PairSummary(frames))] {
      let text = String(decoding:try item.data(),as:UTF8.self)
      for key in ["us","colors","coreGreen","beaconGreen","settings","redGain","iso","clock",
                  "regionNames","identifier","fromUS","cameraModel","pulseUS","time","file"] {
        try check(!text.contains("\""+key+"\":"),"Dato ajeno al resumen")
      }
    }
  }
}

#if os(iOS)
final class RegionalStudyTest: XCTestCase {
  func testStudy() throws { try StudyTest.controls() }
}
#else
#if !BEACON280
@main
#endif
struct StudyRunner {
  typealias T = StudyTest
  typealias R = RegionalCapture
  typealias V = RegionalReference
  typealias S = RegionalStudy

  static func make(_ i:Int, _ mode:String, values:[Double]? = nil) throws -> CMSampleBuffer {
    var pixel: CVPixelBuffer?
    let attrs = [kCVPixelBufferIOSurfacePropertiesKey as String: [:] as [String:Any]]
    let w = 1080, h = 1920
    try R.check(CVPixelBufferCreate(nil,w,h,kCVPixelFormatType_32BGRA,attrs as CFDictionary,&pixel))
    guard let pixel else { throw R.Failure.image }
    try R.check(CVPixelBufferLockBaseAddress(pixel,[]))
    do {
      defer { CVPixelBufferUnlockBaseAddress(pixel,[]) }
      guard let ptr = CVPixelBufferGetBaseAddress(pixel)?.assumingMemoryBound(to:UInt32.self)
      else { throw R.Failure.image }
      let row = CVPixelBufferGetBytesPerRow(pixel)/4
      for y in 0..<h {
        let base = ptr.advanced(by:y*row)
        let seed = y &* 19349663 ^ i &* 83492791
        for x in 0..<w {
          let noise = UInt32((((x &* 73856093) ^ seed) >> 7) & 31)
          base[x] = 0xFFA05A50 + noise*0x00010101
        }
      }
      let signals = values ?? (T.camera(i,mode)+[T.beacon(i)])
      for (k,r) in (R.regions+[R.beacon]).enumerated() {
        let offset = mode=="movimiento" && k<5 ? Int((20*sin(4.9*Double(i)/30)).rounded()) : 0
        let x = w/2 + Int((r.dx*Double(w)).rounded()) + offset
        let y = h/2 + Int((r.dy*Double(w)).rounded())
        let whole = Int(signals[k])
        let cutoff = Int((signals[k]-Double(whole))*65536)
        for j in -23...23 {
          for z in -23...23 {
            let seed = (x+z) &* 2654435761 ^ (y+j) &* 805459861 ^ i &* 15485863
            let roundUp = ((seed &* 1103515245) >> 16) & 65535 < cutoff
            let noise = Int((seed >> 7) & 7) - 3
            let green = UInt32(whole+(roundUp ? 1:0)+noise)
            ptr[(y+j)*row+x+z] = 0xFFB0005A | (green<<8)
          }
        }
      }
    }
    var format:CMVideoFormatDescription?
    try R.check(CMVideoFormatDescriptionCreateForImageBuffer(allocator:nil,imageBuffer:pixel,
                                                             formatDescriptionOut:&format))
    guard let format else { throw R.Failure.image }
    var timing = CMSampleTimingInfo(duration:CMTime(value:1,timescale:30),
      presentationTimeStamp:CMTime(value:Int64(125+i),timescale:30),decodeTimeStamp:.invalid)
    var sample:CMSampleBuffer?
    try R.check(CMSampleBufferCreateReadyWithImageBuffer(allocator:nil,imageBuffer:pixel,
        formatDescription:format,sampleTiming:&timing,sampleBufferOut:&sample))
    guard let sample else { throw R.Failure.image }
    return sample
  }

  static func capture(_ mode:String) throws -> R.Report {
    let rate = mode=="estable2" ? 2_000_000:12_000_000
    let take = try R.Take(bitrate:rate,sync:true,compareCore:true)
    for i in 0..<T.n {
      if i>0 { Thread.sleep(forTimeInterval:0.055) }
      try autoreleasepool {
        let frame = try make(i,mode)
        try T.check(try take.push(frame,settings:T.settings),"Faltan cuadros")
      }
    }
    return try take.finish()
  }

  static func run() throws {
    let args = CommandLine.arguments
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys]
    let decoder = JSONDecoder()
    if args.count==3 && args[1]=="--par" {
      let report = try decoder.decode(R.Report.self,from:V.read(URL(fileURLWithPath:args[2])))
      let pair = S.PairSummary(try V.reviewed(report))
      print(String(decoding:try S.Observation.pair(pair).data(),as:UTF8.self))
      return
    }
    if args.count==4 && args[1]=="--comparar" {
      let report = try decoder.decode(R.Report.self,from:V.read(URL(fileURLWithPath:args[2])))
      let ref = try decoder.decode(V.Source.self,from:V.read(URL(fileURLWithPath:args[3])))
      guard let output = try S.inspect(report,ref).1 else { throw V.Failure.format }
      print(String(decoding:try S.Observation.reference(output).data(),as:UTF8.self))
      return
    }
    try T.controls()
    if args.count==2 && args[1]=="--pruebas" {
      let sample = try make(0,"estable12")
      guard let image = CMSampleBufferGetImageBuffer(sample) else { throw R.Failure.image }
      try R.check(CVPixelBufferLockBaseAddress(image,[]))
      let stride = CVPixelBufferGetBytesPerRow(image)/4
      let pixels = CVPixelBufferGetBaseAddress(image)!.assumingMemoryBound(to:UInt32.self)
      for y in 954...966 {
        pixels.advanced(by:y*stride+534).update(repeating:0xFFFFFFFF,count:13)
      }
      try R.check(CVPixelBufferUnlockBaseAddress(image,[]))
      let row = try R.Frame.sample(image,at:0,sync:true,compareCore:true)
      try T.check(row.colors[0].greenHigh==169 && row.coreGreen?[0]==nil,"Recorte en núcleo")
      let other = try R.Frame.sample(image,at:0,sync:false,compareCore:true)
      try T.check(other.coreGreen==nil && other.beaconGreen==nil,"Captura normal")
      print("Controles 271 correctos")
      return
    }
    guard args.count==3 && args[1]=="--sintetico" else { throw V.Failure.format }
    let folder = URL(fileURLWithPath:args[2],isDirectory:true)
    func save<D:Encodable>(_ x:D,_ name:String) throws {
      try encoder.encode(x).write(to:folder.appendingPathComponent(name+".json"),options:.atomic)
    }
    for mode in T.tests {
      let ref = T.source(mode)
      try save(ref,mode+"-fuente")
      let report = try capture(mode)
      try save(report,mode)
      guard let result = try S.inspect(report,ref).1 else { throw V.Failure.support }
      try save(result,mode+"-resultado")
      print(mode,result.consistency,result.changes.shared,result.changes.codec)
    }
  }

  static func main() {
    do { try run() }
    catch { print("Error de comparación",error); exit(1) }
  }
}
#endif

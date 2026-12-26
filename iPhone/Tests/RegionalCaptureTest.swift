import AVFoundation
import Foundation
#if os(iOS)
import XCTest
@testable import Capilar
#endif

enum RegionalTests {
  typealias R = RegionalCapture
  enum ErrorCase: Error { case check(String) }
  static func expect(_ condition: Bool, _ name:String) throws {
    if !condition { throw ErrorCase.check(name) }
  }
  static func reject(_ block: () throws -> Void) throws {
    do { try block() } catch is R.Failure { return }
    throw ErrorCase.check("No rechazó una entrada inválida")
  }

  // Cambio local, referencia cercana parcialmente afectada y textura móvil.
  // Las operaciones se hacen en niveles de cámara de ocho bits.
  static func synthetic(_ i:Int, width:Int, height:Int, levels:Int,
                        noisy:Bool, stamp:Int? = nil, floor:Double? = nil) throws -> CMSampleBuffer {
    var pixel: CVPixelBuffer?
    let attrs = [kCVPixelBufferIOSurfacePropertiesKey as String: [:] as [String:Any]]
    try R.check(CVPixelBufferCreate(nil,width,height,kCVPixelFormatType_32BGRA,
                                   attrs as CFDictionary,&pixel))
    guard let pixel else { throw ErrorCase.check("Búfer vacío") }
    try R.check(CVPixelBufferLockBaseAddress(pixel,[]))
    do {
      defer { CVPixelBufferUnlockBaseAddress(pixel,[]) }
      guard let base = CVPixelBufferGetBaseAddress(pixel) else { throw ErrorCase.check("Píxeles") }
      let row = CVPixelBufferGetBytesPerRow(pixel)
      let rise = Double(i%60)
      let distance = abs(rise - 30.0)
      let fraction = max(0.0, 1.0 - distance / 22.0)
      let change = Int((Double(levels) * fraction).rounded())
      // El cuarto ensayo usa el mismo ruido y un estímulo fraccional.
      // El cuantizador de 8 bits recibe un tramado uniforme reproducible.
      let residual = max(floor ?? 0, exp(-log(10)*Double(i)/(30*7.64)))
      let signal = Double(levels)*residual
      let whole = Int(signal)
      let cutoff = Int((signal-Double(whole))*65536)
      for y in 0..<height {
        var p = base.advanced(by:y*row).assumingMemoryBound(to:UInt8.self)
        let dy = abs(y-height/2)
        for x in 0..<width {
          let dx = abs(x-width/2)
          let value: Int
          if floor != nil {
            let mix = (x &* 2654435761) ^ (y &* 805459861) ^ (i &* 15485863)
            let code = whole + ((((mix &* 1103515245) >> 16) & 65535) < cutoff ? 1 : 0)
            value = dx<width/9 && dy<width/9 ? code : 0
          } else {
            value = dx<width/9 && dy<width/9 ? change : (dy<width/4 ? change/3 : 0)
          }
          let texture = noisy ? (((x &* 73856093 ^ y &* 19349663 ^ i &* 83492791) >> 7) & 31)-16 : 0
          p[0] = UInt8(106+texture)
          p[1] = UInt8(136+value+texture)
          p[2] = UInt8(198+texture)
          p[3] = 255
          p += 4
        }
      }
    }
    var format: CMVideoFormatDescription?
    try R.check(CMVideoFormatDescriptionCreateForImageBuffer(allocator:nil,imageBuffer:pixel,formatDescriptionOut:&format))
    guard let format else { throw ErrorCase.check("Formato") }
    let time = CMTime(value:Int64(stamp ?? (123000+i*2000+i%5)),timescale:60000)
    var timing = CMSampleTimingInfo(duration:CMTime(value:1,timescale:30),presentationTimeStamp:time,decodeTimeStamp:.invalid)
    var sample: CMSampleBuffer?
    try R.check(CMSampleBufferCreateReadyWithImageBuffer(allocator:nil,imageBuffer:pixel,formatDescription:format,
                                                       sampleTiming:&timing,sampleBufferOut:&sample))
    guard let sample else { throw ErrorCase.check("Muestra vacía") }
    return sample
  }

  static func exercise(width:Int,height:Int,bitrate:Int,levels:Int,noisy:Bool,frames:Int,floor:Double? = nil) throws -> R.Report {
    let take = try R.Take(width:width,height:height,bitrate:bitrate)
    let settings = R.Settings(exposureSeconds:1/60,iso:80,redGain:2,greenGain:1,blueGain:1.8,lens:0.7,
                              exposureLocked:true,focusLocked:true,whiteBalanceLocked:true)
    let began = ProcessInfo.processInfo.systemUptime
    for i in 0..<frames {
      // No llenar la cola de vídeo artificialmente a cientos de cuadros/s.
      let remaining = began + Double(i)/30 - ProcessInfo.processInfo.systemUptime
      if remaining > 0 { Thread.sleep(forTimeInterval:remaining) }
      try autoreleasepool {
        let sample = try synthetic(i,width:width,height:height,levels:levels,noisy:noisy,floor:floor)
        try expect(try take.push(sample,settings:settings),"Límite inesperado")
      }
    }
    let report = try take.finish()
    try expect(report.direct.count == frames && report.decoded.count == frames,"Parejas")
    try expect(report.maximumOffsetUS <= 4000 && report.gaps == 0 && report.unlocked == 0,"Alineación")
    try expect(report.direct.allSatisfy { $0.colors.count == 7 },"Número de regiones")
    try expect(report.direct[0].settings != nil && report.decoded[0].settings == nil,"Estado de cámara")
    try reject { _ = try take.finish() }
    if levels == 0 { try expect(report.far.informative == 0,"Señal plana") }
    if levels >= 4 && floor == nil { try expect(report.far.informative > 0,"Contraste ausente") }
    return report
  }
}

#if os(iOS)
final class RegionalCaptureTest: XCTestCase {
  func testRegions() throws { try RegionalTests.integrity() }
}
#else
@main
struct RegionalRunner {
  static func main() {
    do { try run() }
    catch { print("Fallo en el ensayo",error); exit(1) }
  }

  static func run() throws {
    try RegionalTests.integrity()
    let folder = URL(fileURLWithPath:CommandLine.arguments[1],isDirectory:true)
    let jobs: [(String,Int,Int,Bool,Double?)] = [
      ("plano",12,0,false,nil),("debil",12,2,true,nil),("alto",12,12,true,nil),
      ("bajaTasa",2,12,true,nil),("cruce",12,4,true,0),
      ("detencion",12,4,true,0.1058),("repeticion",12,4,true,0)]
    for (name,mbps,amplitude,noisy,floor) in jobs {
      let report = try RegionalTests.exercise(width:1080,height:1920,bitrate:mbps*1_000_000,
                                               levels:amplitude,noisy:noisy,frames:floor == nil ? 90 : 298,floor:floor)
      let encoder = JSONEncoder()
      encoder.outputFormatting = [.sortedKeys]
      let data = try encoder.encode(report)
      try data.write(to:folder.appendingPathComponent(name+".json"))
      print(name,report.direct.count,report.far.informative,report.far.weakened,report.far.reversed,data.count)
    }
  }
}
#endif
extension RegionalTests {
  static func integrity() throws {
    try reject { _ = try R.Take(width:140,height:100) }
    func read(_ sample: CMSampleBuffer) throws -> R.Frame {
      guard let buffer = CMSampleBufferGetImageBuffer(sample) else { throw ErrorCase.check("Sin imagen") }
      return try R.Frame.sample(buffer,at:0)
    }
    let first = try synthetic(0,width:244,height:400,levels:0,noisy:false)
    let actual = try read(first)
    try expect(actual.colors.allSatisfy { $0.r == 198 && $0.g == 136 && $0.b == 106 },"Orden BGRA y stride")
    try reject { _ = try read(synthetic(1,width:200,height:192,levels:0,noisy:false)) }
    let take = try R.Take(width:244,height:400)
    try expect(try take.push(first),"Inicio")
    try reject { _ = try take.push(first) }
    try expect(try !take.push(synthetic(1,width:244,height:400,levels:1,noisy:false,
                                        stamp:123000+2400000)),"Tope de 40 s")
    take.cancel()
    try reject { _ = try take.finish() }
    try reject { _ = try take.push(first) }

    func frames(_ gain:Double, offset:Int64 = 0, gap:Int64 = 0, clip:Bool = false) -> [R.Frame] {
      (0..<10).map { i in
        let y = 120+gain*Double(i)
        let point = R.Color(r:255,g:y,b:88,redHigh:4,greenHigh:clip && i==4 ? 5 : 0,greenLow:0)
        let ref = R.Color(r:180,g:120,b:90,redHigh:0,greenHigh:0,greenLow:0)
        return R.Frame(us:Int64(i)*33_333 + offset + (i>=5 ? gap:0),
                       colors:Array(repeating:point,count:5)+[point,ref],settings:nil)
      }
    }
    func compare(_ a:[R.Frame],_ b:[R.Frame]) throws -> R.Report {
      try R.compare(a,b,width:128,height:240,bitrate:12_000_000,drops:2)
    }
    let a = frames(1)
    let identical = try compare(a,a)
    try expect(identical.far.informative == 3 && identical.far.weakened == 0,"Ventanas válidas")
    try expect(identical.near.informative == 0 && identical.far.meanAbsoluteError == 0,"Testigos")
    try expect(identical.unlocked == 10 && identical.redWarnings == 10 && identical.cameraDrops == 2,"Alertas")
    try expect(R.Spatial.centerRing.analyze(identical).informative == 0,"Verde central uniforme")
    try expect(R.Spatial.nearFar.analyze(identical).informative == 3,"Cambio exclusivo de testigo")
    func isolated(_ input: [R.Frame], index: Int) -> [R.Frame] {
      input.map { f in
        var c = Array(repeating:f.colors[6], count:7)
        c[index] = f.colors[0]
        return R.Frame(us:f.us,colors:c,settings:nil)
      }
    }
    let centerOnly = try compare(isolated(a,index:0),isolated(frames(-1),index:0))
    try expect(R.Spatial.centerRing.analyze(centerOnly).reversed == 3,"Cambio exclusivo de centro")
    try expect(R.Spatial.nearFar.analyze(centerOnly).informative == 0,"Testigos sin cambio")
    let ringClip = try compare(isolated(frames(1,clip:true),index:1),a)
    try expect(R.Spatial.centerRing.analyze(ringClip).valid == 9,"Saturación en anillo")
    try expect(R.Spatial.nearFar.analyze(ringClip).valid == 10,"Testigos independientes del anillo")
    let witnessClip = try compare(isolated(frames(1,clip:true),index:5),a)
    try expect(R.Spatial.centerRing.analyze(witnessClip).valid == 10,"Anillo independiente del testigo")
    try expect(R.Spatial.nearFar.analyze(witnessClip).valid == 9,"Saturación en testigo")
    let flat = try compare(a,frames(0,offset:4_000))
    try expect(flat.maximumOffsetUS == 4000 && flat.far.weakened == 3 && flat.far.reversed == 0,"Atenuación")
    let reversed = try compare(a,frames(-1))
    try expect(reversed.far.reversed == 3 && reversed.far.worst != nil,"Inversión")
    let clipped = try compare(a,frames(1,clip:true))
    try expect(clipped.far.valid == 9 && clipped.far.windows == 0,"No cruzar saturación")
    let sparse = frames(1,gap:50_000)
    let interrupted = try compare(sparse,sparse)
    try expect(interrupted.gaps == 1 && interrupted.far.windows == 0,"No cruzar huecos")
    try reject { _ = try compare(a,frames(1,offset:4001)) }
    try reject { _ = try compare(a,Array(a.dropLast())) }
    try reject { _ = try compare([a[1],a[1]],[a[1],a[1]]) }
    try reject { _ = try compare([a[0]],[a[0]]) }
    try reject { _ = try R.stamp(.invalid) }
  }
}

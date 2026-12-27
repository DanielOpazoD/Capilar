import AVFoundation
import Foundation
#if os(iOS)
import XCTest
@testable import Capilar
#endif

enum InstrumentTest {
  typealias R = RegionalCapture
  typealias V = RegionalReference
  static let onsets = [13,35,76,109,157,194,236]
  static let n = 252
  static let settings = R.Settings(exposureSeconds:1/60,iso:80,redGain:2,greenGain:1,blueGain:1.8,
                                  lens:0.7,exposureLocked:true,focusLocked:true,whiteBalanceLocked:true)
  enum ErrorCase: Error { case check(String) }
  static func check(_ ok:Bool,_ message:String) throws {
    if !ok { throw ErrorCase.check(message) }
  }

  static func green(_ t:Double) -> [Double] {
    let lighting = 5*sin(1.2*t)
    let ring = 124 + lighting + 5.8*sin(2.9*t)
    return [143+lighting+9*sin(4.1*t),ring-1,ring+1,ring-2,ring+2,
            120+lighting+2.8*cos(3.7*t),118+lighting]
  }

  // El reloj externo expresa eventos en microsegundos de su propio origen.
  // La señal de control se genera antes de leer la salida del códec.
  static func makeSource() -> V.Source {
    let jitter = [0.0,-4300,7700,-6000,1800,5200,0]
    let pulses = onsets.enumerated().map { k,i -> Int64 in
      let t = (Double(i)-0.5)*1e6/30 + jitter[k]
      return Int64((234000+1.004*t).rounded())
    }
    let frames = (0...2200).map { k -> V.Source.Row in
      let us = k*4000
      return V.Source.Row(us:Int64(us),green:green((Double(us)-234000)/1_004_000))
    }
    return V.Source(schema:"capilar-green-268",origin:"synthetic",calibrated:true,
                    pulseUS:pulses,frames:frames)
  }

  static func light(_ i:Int) -> Double {
    onsets.contains(where:{ $0<=i && i<$0+5 }) ? 205 : 45
  }

  static func fake(_ i:Int, shift:Int = 0, active:Bool = true,
                   clip:Bool = false) -> R.Frame {
    let colors = green(Double(i)/30).map {
      R.Color(r:170,g:$0,b:92,redHigh:0,greenHigh:clip ? 1521:0,greenLow:0)
    }
    return R.Frame(us:Int64((Double(i)*1e6/30).rounded()),colors:colors,
                   settings:active ? settings:nil,beaconGreen:light(i-shift))
  }

  static func controls() throws -> [String] {
    let frames = (0..<n).map { fake($0) }
    let source = makeSource()
    func report(_ a:[R.Frame],_ b:[R.Frame], drops:Int=0) throws -> R.Report {
      try R.compare(a,b,width:1080,height:1920,bitrate:12_000_000,drops:drops)
    }
    let good = try report(frames,frames)
    let result = try V.compare(good,source)
    try check(result.clock.directUS.count==7 && result.windows>200,"Emparejamiento")
    try check(result.metrics.allSatisfy { $0.codecError==0 && $0.directError<0.0001 },
              "El reloj debe recuperar el cambio de referencia")
    var rejections:[String] = []
    func reject(_ name:String,_ expected:V.Failure,_ report:R.Report,_ ref:V.Source) throws {
      do { _ = try V.compare(report,ref) }
      catch let e as V.Failure where e == expected {
        rejections.append(name)
        return
      }
      throw ErrorCase.check(name)
    }
    var display = V.Source(schema:"capilar-clock-268",origin:"display",calibrated:false,
                           pulseUS:source.pulseUS,frames:[])
    let checkClock = try V.compare(good,display)
    try check(checkClock.metrics.isEmpty && checkClock.windows==0 && checkClock.origin=="display",
              "Una pantalla solo informa sincronía")
    display.calibrated = true
    try reject("pantalla declarada calibrada",.format,good,display)
    var ref = source
    ref.pulseUS[2] += 85000
    try reject("marca interior desplazada",.timing,good,ref)
    ref = source
    ref.pulseUS.remove(at:2)
    try reject("marca ausente",.timing,good,ref)
    ref = source
    ref.pulseUS = ref.pulseUS.map { Int64(Double($0)*1.06) }
    try reject("deriva",.timing,good,ref)
    ref = source
    ref.pulseUS = (0..<7).map { Int64(700_000+1_000_000*$0) }
    try reject("marcas periódicas",.timing,good,ref)
    ref = source
    ref.calibrated = false
    try reject("sin calibración",.format,good,ref)
    ref = source
    ref.frames.removeSubrange(551...553)
    try reject("referencia interrumpida",.continuity,good,ref)
    ref = source
    ref.frames[130].green[2] = 254
    try reject("referencia saturada",.format,good,ref)
    ref = source
    ref.frames[550].green.removeLast()
    try reject("referencia incompleta",.format,good,ref)
    ref = source
    ref.frames[210].us = ref.frames[209].us
    try reject("reloj duplicado",.continuity,good,ref)
    var a = frames
    a[92] = fake(92,active:false)
    try reject("pérdida de bloqueo",.continuity,report(a,frames),source)
    try reject("descarte",.continuity,report(frames,frames,drops:1),source)
    a = frames
    a.remove(at:170)
    try reject("hueco de cámara",.continuity,report(a,a),source)
    let delayed = (0..<n).map { fake($0,shift:1) }
    try reject("pulso del códec retrasado",.timing,report(frames,delayed),source)
    let clipped = (0..<n).map { fake($0,clip:true) }
    try reject("sin verde útil",.support,report(clipped,clipped),source)
    a = frames
    a[150].beaconGreen = nil
    try reject("sin baliza",.beacon,report(a,a),source)
    a = frames
    a[216].beaconGreen = 205
    try reject("destello",.beacon,report(a,a),source)
    ref = source
    for i in ref.frames.indices { ref.frames[i].green.swapAt(0,5) }
    let wrong = try V.compare(good,ref)
    try check(wrong.metrics[2].directError > 0.02,"Mismas marcas no prueban el sitio")
    return rejections
  }
}

#if os(iOS)
final class RegionalReferenceTest: XCTestCase {
  func testAlignment() throws { _ = try InstrumentTest.controls() }
}
#else
@main
struct ReferenceRunner {
  typealias T = InstrumentTest
  typealias R = RegionalCapture
  typealias V = RegionalReference

  static func make(_ i:Int, moving:Bool) throws -> CMSampleBuffer {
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
      ptr.update(repeating:0xFFB0655A,count:row*h)
      let signals = T.green(Double(i)/30)+[T.light(i)]
      for (k,r) in (R.regions+[R.beacon]).enumerated() {
        let offset = moving && k<5 ? Int((20*sin(4.9*Double(i)/30)).rounded()) : 0
        let x = w/2 + Int((r.dx*Double(w)).rounded()) + offset
        let y = h/2 + Int((r.dy*Double(w)).rounded())
        let code = UInt32(signals[k].rounded())
        for j in -23...23 {
          let start = ptr.advanced(by:row*(y+j)+x-23)
          start.update(repeating:0xFFB0005A | (code<<8),count:47)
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

  static func capture(moving:Bool) throws -> R.Report {
    let take = try R.Take(sync:true)
    for i in 0..<T.n {
      // Sin ráfagas para recuperar tiempo si hay otros ensayos en el equipo.
      // Solo los PTS de entrada definen el tiempo simulado de 30 cuadros/s.
      if i>0 { Thread.sleep(forTimeInterval:0.045) }
      try autoreleasepool {
        let frame = try make(i,moving:moving)
        try T.check(try take.push(frame,settings:T.settings),"Toma incompleta")
      }
    }
    return try take.finish()
  }

  static func run() throws {
    let args = CommandLine.arguments
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys]
    let decoder = JSONDecoder()
    if args.count == 4 && args[1] == "--comparar" {
      let report = try decoder.decode(R.Report.self, from:V.read(URL(fileURLWithPath:args[2])))
      let source = try decoder.decode(V.Source.self, from:V.read(URL(fileURLWithPath:args[3])))
      let audit = try V.compare(report,source)
      print(String(decoding:try encoder.encode(audit),as:UTF8.self))
      return
    }
    guard args.count == 3 && args[1] == "--sintetico" else { throw V.Failure.format }
    let folder = URL(fileURLWithPath:args[2],isDirectory:true)
    func save<D:Encodable>(_ x:D,_ name:String) throws {
      try encoder.encode(x).write(to:folder.appendingPathComponent(name+".json"))
    }
    try save(T.controls(),"rechazos")
    let source = T.makeSource()
    try save(source,"fuente")
    var swapped = source
    for i in swapped.frames.indices { swapped.frames[i].green.swapAt(0,5) }
    for moving in [false,true] {
      let name = moving ? "movil":"fijo"
      let report = try capture(moving:moving)
      try save(report,name)
      let result = try V.compare(report,source)
      try save(result,name+"-resultado")
      if !moving {
        try save(V.compare(report,swapped),"intercambio-resultado")
      }
      print(name,result.windows,result.metrics[2].directError,result.metrics[2].codecError)
    }
  }

  static func main() {
    do { try run() }
    catch { print("Comparación fallida",error); exit(1) }
  }
}
#endif

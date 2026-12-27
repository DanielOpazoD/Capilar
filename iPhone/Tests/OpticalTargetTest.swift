import AVFoundation
import Foundation
#if os(iOS)
import XCTest
@testable import Capilar
#endif

enum OpticalChecks {
  enum Failure: Error { case geometry, fixture, result, timeout, encoding, expectedRejection, precision }
  enum Control: String { case valid, staticImage, stalled, flash, noMarker, earlyEnd, gap, occlusion, jump, lamp, step, sector, doubleMarker, late }
  static let onset = 3.5

  static func fraction(_ t: Double, _ t90: Double, _ control: Control) -> Double {
    if control == .staticImage { return 1 }
    if t < -1.5 { return 1 }
    if t < 0 { return 0 }
    if control == .step { return 1 }
    if control == .flash { return t >= 1 && t < 1.3 ? 1 : 0 }
    let amount = 1-pow(10.0,-t/(control == .late ? 12 : t90))
    return control == .stalled ? min(0.89,amount) : amount
  }

  /// Independiente del localizador de imagen. Verifica que se use la marca
  /// de inicio y no el primer cuadro de recuperación visible.
  static func series(_ t90: Double, _ control: Control = .valid, lag: Double = 0) -> OpticalTarget.Outcome {
    var track = OpticalTarget.Track()
    for i in 0..<416 {
      let time = Double(i)/30, t = time-onset
      if control == .gap && i==106 { continue }
      if control == .earlyEnd && i>320 { break }
      let x = control == .jump && t > 0.4 ? 180.0 : 140
      let y = control == .lamp && t > 0.6 ? 192.0 : 220
      let q = fraction(t >= 0 ? t-lag : t,t90,control)
      let frame = OpticalTarget.Frame(position:.init(x:x,y:160,radius:50),
         light:t >= 0 && control != .noMarker, contrast:Array(repeating:12+q*80,count:12),white:y)
      track.frames.append((time,control == .occlusion && i == 174 ? nil : frame))
    }
    return OpticalTarget.measure(track)
  }

  static func checks() throws {
    for t in [0.6, 1, 2, 3, 5, 6, 7, 8, 9] {
      let value = try series(t).get()
      guard abs(value.t90-t) < 0.003, abs(value.start-onset) < 0.001 else { throw Failure.precision }
    }
    // Dos niveles de contraste perdidos en la cola pueden demorar el cruce
    // sin alterar el resto de la curva exponencial del disco.
    let ts = (0...300).map { Double($0)/30 }
    let ys = ts.map { fraction($0,6,.valid) - ($0 > 5 ? 0.02 : 0.0) }
    guard let fit = OpticalTarget.scaleOfDisk(times:ts,values:ys,crossing:6.58),
          abs(fit-6)<0.001,
          OpticalTarget.scaleOfDisk(times:ts,values:ys,crossing:9) == nil,
          OpticalTarget.scaleOfDisk(times:ts,values:ts.map { min($0/6,1) },crossing:5.4) == nil
    else { throw Failure.precision }
    let delayed = try series(2,lag:0.4).get()
    guard abs(delayed.t90-2.4)<0.003 else { throw Failure.precision }
    let controls: [(Control,OpticalTarget.Rejection)] = [
      (.staticImage,.contrast),(.stalled,.recovery),(.flash,.recovery),
      (.noMarker,.marker),(.earlyEnd,.short),(.gap,.cadence),
      (.occlusion,.tracking),(.jump,.tracking),(.lamp,.contrast),(.step,.recovery),(.late,.recovery)
    ]
    for (control,reason) in controls {
      guard case .failure(let actual) = series(2,control), actual == reason else {
        print("Rechazo inesperado",control,series(2,control))
        throw Failure.expectedRejection
      }
    }
    print("PASS · 9 tiempos, 1 pausa, 11 controles")
  }

  static func frame(_ index: Int, _ t90: Double, _ control: Control, _ moving: Bool,
                    _ w: Int, _ h: Int) throws -> CMSampleBuffer {
    let t = Double(index)/30-onset
    let shift = Double(h)*(moving ? 0.068 : 0)
    let jump = control == .jump && t > 0.4 ? Int(0.092*Double(h)) : 0
    let x = w/2+Int(shift*sin(t*1.8))+jump, y = h/2+Int(shift*cos(t*1.3))
    let radius = Int(Double(h)*0.17)
    let fraction = fraction(t,t90,control)
    let red = UInt32((166+24*fraction).rounded())
    let green = UInt32((154-56*fraction).rounded())
    let blue = UInt32((138-19*fraction).rounded())
    let color: UInt32 = 0xff000000 | (red<<16) | (green<<8) | blue
    let pulse = control == .doubleMarker && (4...5).contains(t)
    let cue: UInt32 = t >= 0 && control != .noMarker && !pulse ? 0xffededed : 0xff171717
    var image: CVPixelBuffer?
    guard CVPixelBufferCreate(nil,w,h,kCVPixelFormatType_32BGRA,nil,&image)==0,
          let image, CVPixelBufferLockBaseAddress(image,[])==0 else { throw Failure.fixture }
    do {
      defer { CVPixelBufferUnlockBaseAddress(image,[]) }
      guard let base = CVPixelBufferGetBaseAddress(image) else { throw Failure.fixture }
      let stride = CVPixelBufferGetBytesPerRow(image)
      var white: UInt32 = control == .lamp && t > 0.6 ? 0xffbebebe : 0xffdedede
      memset_pattern4(base,&white,stride*h)
      let mask = Double(radius*radius)
      if control != .occlusion || index != 174 {
        for j in -radius...radius {
          let row = base.advanced(by:(y+j)*stride).assumingMemoryBound(to:UInt32.self)
          for i in -radius...radius {
            let rr = Double(i*i+j*j)/mask
            if rr <= 1 {
              let tile = control == .sector && i > 0 && t >= 0 ? 0xffa69a8a : color
              row[x+i] = rr < 0.12*0.12 ? cue : rr < 0.78*0.78 ? tile : 0xff171717
            }
          }
        }
      }
    }
    if index % 15 == 0 {
      guard let detected = OpticalTarget.inspect(image,near:nil),
            abs(detected.position.x-Double(x)) <= 2, abs(detected.position.y-Double(y)) <= 2,
            abs(detected.position.radius-Double(radius)) < 2 else {
        print("Centro perdido",index,x,y)
        throw Failure.geometry
      }
    }
    var desc: CMVideoFormatDescription?
    guard CMVideoFormatDescriptionCreateForImageBuffer(allocator:nil,imageBuffer:image,formatDescriptionOut:&desc) == noErr,
          let desc else { throw Failure.fixture }
    var sample: CMSampleBuffer?
    var timing = CMSampleTimingInfo(duration:CMTime(value:1,timescale:30),
      presentationTimeStamp:CMTime(value:Int64(13200000+index*2000),timescale:60000),decodeTimeStamp:.invalid)
    guard CMSampleBufferCreateReadyWithImageBuffer(allocator:nil,imageBuffer:image,formatDescription:desc,
      sampleTiming:&timing,sampleBufferOut:&sample)==noErr, let sample else { throw Failure.fixture }
    return sample
  }

  private final class Signal: @unchecked Sendable {
    var value: Result<CaptureLab.Report,Error>?
    let ready = DispatchSemaphore(value:0)
  }

  static func roundTrip(_ t90: Double, _ control: Control, _ moving: Bool, full: Bool = false) throws {
    let w = full ? 1920 : 512, h = full ? 1080 : 320
    let probe = OpticalTarget()
    let url = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString + ".mov")
    defer { try? FileManager.default.removeItem(at:url) }
    let take = try CaptureLab.Take(url:url,width:w,height:h,bitrate:full ? 12_000_000 : 1_000_000,
                                   live:true,probe:probe)
    defer { take.cancel() }
    for i in 0..<412 {
      try autoreleasepool {
        let sample = try frame(i,t90,control,moving,w,h)
        let deadline = Date().addingTimeInterval(15)
        while !take.ready && i > 0 {
          guard Date() < deadline else { throw Failure.timeout }
          Thread.sleep(forTimeInterval:0.002)
        }
        guard try take.push(sample) == .recorded else { throw Failure.encoding }
      }
    }
    let done = Signal()
    take.finish { result in done.value = result; done.ready.signal() }
    guard done.ready.wait(timeout:.now()+90) == .success,
          let status = done.value, try status.get().matched == 412 else { throw Failure.timeout }
    let report = probe.result()
    let rendered: Double? = control == .valid ? (0...300).first(where: { i in
      // Primer cruce R−G del estímulo ya redondeado, sin consultar el lector.
      let q = 1 - pow(10.0,-Double(i)/(30*t90))
      return (166+24*q).rounded() - (154-56*q).rounded() >= 12+72
    }).map { Double($0)/30 } : nil
    func describe(_ outcome: OpticalTarget.Outcome) -> String {
      switch outcome {
      case .success(let r): return String(r.t90)
      case .failure(let cause): return String(describing:cause)
      }
    }
    func format(_ value: Double?) -> String { value.map { String($0) } ?? "-" }
    print(["ROW", String(w), control.rawValue, moving ? "1" : "0",
           control == .valid ? String(t90) : "-",format(rendered),
           describe(report.direct),describe(report.movie),format(report.difference),
           String(report.paired),format(report.centerShift),format(report.temporalError)].joined(separator:"\t"))
    guard report.total == 412 else { throw Failure.result }
    if control == .valid {
      let a = try report.direct.get(), b = try report.movie.get()
      print("Cruce MOV observado",b.rawT90,"estimación del patrón",b.t90)
      guard let rendered, a.t90 == a.rawT90, abs(a.t90-rendered)<0.034,
            abs(a.t90-t90)<0.5, abs(b.t90-t90)<0.5, report.difference != nil,
            report.paired == 412, !moving || a.excursion > Double(h)*0.08 else { throw Failure.precision }
    } else {
      guard case .failure = report.direct, case .failure = report.movie, report.difference == nil else {
        throw Failure.expectedRejection
      }
    }
  }
}

#if os(iOS)
final class OpticalTargetTest: XCTestCase {
  func testTime() throws { try OpticalChecks.checks() }
  func testMoving() throws { try OpticalChecks.roundTrip(6,.valid,true) }
}
#else
@main struct OpticalTargetTest {
  static func main() throws {
    setbuf(stdout,nil)
    try OpticalChecks.checks()
    for t in [1.0,3,6,7,8] {
      for moving in [false,true] { try OpticalChecks.roundTrip(t,.valid,moving) }
    }
    for control in [OpticalChecks.Control.staticImage,.stalled,.flash,.noMarker,.occlusion,
                    .step,.lamp,.jump,.sector,.doubleMarker,.late] {
      try OpticalChecks.roundTrip(3,control,true)
    }
    try OpticalChecks.roundTrip(7,.valid,true,full:true)
    try OpticalChecks.roundTrip(8,.valid,false,full:true)
    try OpticalChecks.roundTrip(3,.stalled,true,full:true)
    print("PASS · ciclo 156")
  }
}
#endif

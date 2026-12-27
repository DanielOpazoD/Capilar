import AVFoundation
import Foundation
#if os(iOS)
import XCTest
@testable import Capilar
#endif

enum LabChecks {
  typealias RGB = CaptureLab.RGB
  typealias Sample = CaptureLab.Sample
  enum Failure: Error { case fixture, metrics, acceptedInvalidData, timeout, encode }
  static func requireFailure(_ work: () throws -> Void) throws {
    do { try work() } catch is CaptureLab.Failure { return }
    throw Failure.acceptedInvalidData
  }

  static func integrity() throws {
    let ref = [0, 1, 3].map {
      Sample(time: Double($0)/30, colors: Array(repeating: RGB(140, 100, 60), count: 13))
    }
    let a = try CaptureLab.compare(ref, ref)
    guard a.matched == 3, a.gaps == 1, a.meanError == 0, a.chromaChangeError == 0 else {
      throw Failure.metrics
    }
    var changed = ref
    changed[1] = Sample(time: 1/30.0 + 0.002, colors: Array(repeating: RGB(139,102,60), count: 13))
    let b = try CaptureLab.compare(ref, changed, dropped: 1, skipped: 2)
    guard abs(b.maxOffsetMS-2) < 1e-8, b.peakError == 2, b.dropped == 1, b.skipped == 2,
          b.channelError == RGB(1,2,0)/3, b.chromaChangeError == 3 else { throw Failure.metrics }
    guard b.worstChromaSpread == 3, b.chromaBias == -1 else { throw Failure.metrics }
    let shifted = ref.map { Sample(time:$0.time, colors:$0.colors.map { $0 + RGB(2,1,0) }) }
    let c = try CaptureLab.compare(ref, shifted)
    guard c.chromaBias == 1, c.worstChromaSpread == 0, c.chromaChangeError == 0 else {
      throw Failure.metrics
    }
    let long = (0..<20).map { Sample(time: Double($0)/30, colors: ref[0].colors) }
    var spike = long
    spike[0] = Sample(time:0, colors:Array(repeating:RGB(190,100,60), count:13))
    let d = try CaptureLab.compare(long, spike)
    guard d.peakError == 50, d.worstChromaSpread == 0 else { throw Failure.metrics }
    var local = spike
    var location = ref[0].colors
    location[7] += RGB(0,4,0)
    for j in 1...2 { local[j] = Sample(time:long[j].time, colors:location) }
    guard try CaptureLab.compare(long, local).worstChromaSpread == 4 else { throw Failure.metrics }
    for t in [0, 1/30.0 + 0.005, .nan, .infinity] {
      changed[1] = Sample(time:t, colors:ref[1].colors)
      try requireFailure { _ = try CaptureLab.compare(ref, changed) }
    }
    try requireFailure { _ = try CaptureLab.compare(ref, Array(ref.dropLast())) }
    try requireFailure { _ = try CaptureLab.compare([ref[0],ref[2]], [ref[0],ref[2]]) }
    changed[1] = Sample(time:ref[1].time, colors:[])
    try requireFailure { _ = try CaptureLab.compare(ref, changed) }
    let white = try frame(0, w: 229, h: 197, solid: true)
    guard let image = CMSampleBufferGetImageBuffer(white),
          try Sample.read(image, time: 0).colors == Array(repeating: RGB(60,120,240), count:13)
    else { throw Failure.fixture }
    let small = try frame(0, w: 100, h: 100, solid: true)
    guard let tiny = CMSampleBufferGetImageBuffer(small) else { throw Failure.fixture }
    try requireFailure { _ = try Sample.read(tiny, time: 0) }
  }

  /// Patrón determinista de textura, transición suave y franja móvil.
  /// No es un simulador de fisiología. El instante inicial es distinto de cero.
  static func frame(_ i: Int, w: Int, h: Int, solid: Bool = false) throws -> CMSampleBuffer {
    var pixelBuffer: CVPixelBuffer?
    guard CVPixelBufferCreate(nil, w, h, kCVPixelFormatType_32BGRA, nil, &pixelBuffer) == 0,
          let image = pixelBuffer,
          CVPixelBufferLockBaseAddress(image, []) == 0 else { throw Failure.fixture }
    do {
      defer { CVPixelBufferUnlockBaseAddress(image, []) }
      guard let data = CVPixelBufferGetBaseAddress(image) else { throw Failure.fixture }
      let stride = CVPixelBufferGetBytesPerRow(image)
      let offset = w/2 - 150 + 5*i
      let recovery = Int(26 * (1-exp(-Double(i)/24)))
      for y in 0..<h {
        let row = data.advanced(by:y*stride).assumingMemoryBound(to: UInt8.self)
        for x in 0..<w {
          let noise = ((x &* 73856093 ^ y &* 19349663 ^ i &* 83492791) >> 7) & 15
          let shade = ((x+y)/13)%5 + noise + (abs(x-offset)<22 ? 25 : 0)
          row[x*4] = solid ? 240 : UInt8(89 + shade)
          row[x*4+1] = solid ? 120 : UInt8(155 + shade - recovery)
          row[x*4+2] = solid ? 60 : UInt8(182 + shade + recovery/2)
          row[x*4+3] = 255
        }
      }
    }
    var format: CMVideoFormatDescription?
    guard CMVideoFormatDescriptionCreateForImageBuffer(allocator:nil, imageBuffer:image, formatDescriptionOut:&format) == noErr,
          let format else { throw Failure.fixture }
    var timing = CMSampleTimingInfo(duration: CMTime(value:1,timescale:30),
                                    presentationTimeStamp: CMTime(value:Int64(12345000 + i*2000 + i%5), timescale:60000),
                                    decodeTimeStamp:.invalid)
    var sample: CMSampleBuffer?
    guard CMSampleBufferCreateReadyWithImageBuffer(allocator:nil,imageBuffer:image, formatDescription:format,
                                                   sampleTiming:&timing,sampleBufferOut:&sample) == noErr,
          let sample else { throw Failure.fixture }
    return sample
  }

  private final class Box: @unchecked Sendable {
    var result: Result<CaptureLab.Report,Error>?
    let ready = DispatchSemaphore(value:0)
  }

  @discardableResult
  static func roundTrip(_ bitrate: Int, live: Bool = false) throws -> CaptureLab.Report {
    // Mantener el archivo hasta comprobar su tamaño y terminar la lectura.
    // El sistema puede purgar tmp mientras el simulador está bajo presión.
    let fm = FileManager.default
    let parent = try fm.url(for:.applicationSupportDirectory, in:.userDomainMask,
                            appropriateFor:nil, create:true)
    let folder = parent.appendingPathComponent("Codec-" + UUID().uuidString, isDirectory:true)
    try fm.createDirectory(at:folder, withIntermediateDirectories:false)
    defer { try? fm.removeItem(at:folder) }
    let url = folder.appendingPathComponent("Patron.mov")
    let take = try CaptureLab.Take(url:url, width:1920, height:1080, bitrate:bitrate, live:live)
    defer { take.cancel() }
    for i in 0..<90 {
      if i == 20 { take.noteDrop(); continue }
      try autoreleasepool {
        let frame = try frame(i, w:1920, h:1080)
        let start = Date()
        while !take.ready && i > 0 {
          guard Date().timeIntervalSince(start) < 10 else { throw Failure.timeout }
          Thread.sleep(forTimeInterval:0.002)
        }
        guard try take.push(frame) == .recorded else { throw Failure.encode }
        if i == 1 {
          try requireFailure { _ = try take.push(frame) }
        }
      }
    }
    guard try take.push(frame(1200, w:1920, h:1080)) == .limit else { throw Failure.metrics }
    let box = Box()
    take.finish { response in box.result = response; box.ready.signal() }
    guard box.ready.wait(timeout:.now()+30) == .success, let result = box.result else { throw Failure.timeout }
    let r = try result.get()
    guard r.matched == 89, r.gaps == 1, r.skipped == 0, r.dropped == 1, r.maxOffsetMS <= 4,
          r.meanError < 8, r.chromaChangeError < 8 else { throw Failure.metrics }
    let bytes = try url.resourceValues(forKeys:[.fileSizeKey]).fileSize ?? 0
    guard bytes > 0 else { throw Failure.encode }
    print("target=\(bitrate) live=\(live) bytes=\(bytes)", r)
    return r
  }
}

#if os(iOS)
final class CaptureLabTest: XCTestCase {
  func testIntegrity() throws { try LabChecks.integrity() }
  func testCodec() throws { try LabChecks.roundTrip(12_000_000) }
}
#else
@main struct CaptureLabTest {
  static func main() throws {
    try LabChecks.integrity()
    for rate in [4_000_000, 12_000_000] { try LabChecks.roundTrip(rate) }
    try LabChecks.roundTrip(12_000_000, live:true)
    print("PASS")
  }
}
#endif

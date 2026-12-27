import AVFoundation
import Foundation

/// Control nulo durante los 40 segundos del límite de la aplicación.
/// Centro idéntico en los 1200 cuadros. Sólo cambia la periferia.
@main struct FixedCenter {
  enum Failure: Error { case source, timing, timeout, assertion }
  static let width = 1920, height = 1080

  static func texture(phase: Int) throws -> CVPixelBuffer {
    var image: CVPixelBuffer?
    guard CVPixelBufferCreate(nil, width, height, kCVPixelFormatType_32BGRA, nil, &image) == 0,
          let image, CVPixelBufferLockBaseAddress(image, []) == 0 else { throw Failure.source }
    defer { CVPixelBufferUnlockBaseAddress(image, []) }
    guard let address = CVPixelBufferGetBaseAddress(image) else { throw Failure.source }
    for y in 0..<height {
      let row = address.advanced(by:y*CVPixelBufferGetBytesPerRow(image)).assumingMemoryBound(to:UInt8.self)
      for x in 0..<width {
        let center = max(abs(x-width/2), abs(y-height/2)) <= 125
        let v = center ? 0 : phase
        let shade = ((x*73856093 ^ y*19349663 ^ v*83492791) >> 7) & 15
        let stripe = (x + y + v*12) % 144 < 48 ? 36 : 0
        row[x*4] = UInt8(80 + shade + stripe)
        row[x*4+1] = UInt8(124 + shade + stripe)
        row[x*4+2] = UInt8(166 + shade + stripe + (x%9))
        row[x*4+3] = 255
      }
    }
    return image
  }

  final class Box: @unchecked Sendable {
    let ready = DispatchSemaphore(value:0)
    var result: Result<CaptureLab.Report,Error>?
  }

  static func main() throws {
    let fixed = CommandLine.arguments.contains("--fondo-fijo")
    let frames = try (0..<(fixed ? 1 : 12)).map { try texture(phase:$0) }
    let reference = try CaptureLab.Sample.read(frames[0], time:0).colors
    for image in frames {
      guard try CaptureLab.Sample.read(image, time:0).colors == reference else { throw Failure.source }
    }
    var format: CMVideoFormatDescription?
    guard CMVideoFormatDescriptionCreateForImageBuffer(allocator:nil, imageBuffer:frames[0], formatDescriptionOut:&format) == noErr,
          let format else { throw Failure.source }
    let url = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString + ".mov")
    defer { try? FileManager.default.removeItem(at:url) }
    let take = try CaptureLab.Take(url:url, width:width, height:height)
    defer { take.cancel() }
    for i in 0...1200 {
      try autoreleasepool {
        var timing = CMSampleTimingInfo(duration:CMTime(value:1,timescale:30),
          presentationTimeStamp:CMTime(value:Int64(120003 + i*2000),timescale:60000),
          decodeTimeStamp:.invalid)
        var frame: CMSampleBuffer?
        guard CMSampleBufferCreateReadyWithImageBuffer(allocator:nil, imageBuffer:frames[i%frames.count],
          formatDescription:format,sampleTiming:&timing,sampleBufferOut:&frame) == noErr, let frame else {
          throw Failure.source
        }
        let deadline = Date().addingTimeInterval(10)
        while !take.ready && i > 0 {
          guard Date() < deadline else { throw Failure.timeout }
          Thread.sleep(forTimeInterval:0.002)
        }
        guard try take.push(frame) == (i == 1200 ? .limit : .recorded) else { throw Failure.timing }
      }
    }
    let box = Box()
    take.finish { result in box.result = result; box.ready.signal() }
    guard box.ready.wait(timeout:.now()+90) == .success, let result = box.result else { throw Failure.timeout }
    let r = try result.get()
    guard r.matched == 1200, r.gaps == 0, r.dropped == 0, r.skipped == 0 else { throw Failure.assertion }
    print("Centro invariable, fondo \(fixed ? "fijo" : "cambiante"), 40 s a 30 Hz, 12 Mb/s", r)
  }
}

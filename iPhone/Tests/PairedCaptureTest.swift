import AVFoundation
import Accelerate
import Foundation
#if os(iOS)
import XCTest
@testable import Capilar
#endif

enum PairChecks {
  enum Failure: Error { case image, record, assertion, timeout, fixture }
  static func expectFailure(_ work: () throws -> Void) throws {
    do { try work() } catch is PairedCapture.Failure { return }
    throw Failure.assertion
  }

  static func image(_ raw: Data? = nil) throws -> CVPixelBuffer {
    var image: CVPixelBuffer?
    guard CVPixelBufferCreate(nil,1080,1920,kCVPixelFormatType_32BGRA,nil,&image) == 0,
          let image, CVPixelBufferLockBaseAddress(image,[]) == 0 else { throw Failure.image }
    defer { CVPixelBufferUnlockBaseAddress(image,[]) }
    let stride = CVPixelBufferGetBytesPerRow(image)
    guard let p = CVPixelBufferGetBaseAddress(image) else { throw Failure.image }
    if let raw {
      guard raw.count == 162*288*4 else { throw Failure.fixture }
      try raw.withUnsafeBytes { bytes in
        var src = vImage_Buffer(data:UnsafeMutableRawPointer(mutating:bytes.baseAddress),
                                height:288,width:162,rowBytes:162*4)
        var dst = vImage_Buffer(data:p,height:1920,width:1080,rowBytes:stride)
        guard vImageScale_ARGB8888(&src,&dst,nil,vImage_Flags(kvImageNoFlags)) == 0 else {
          throw Failure.image
        }
      }
    } else {
      var solid: UInt32 = 0xffaa7828
      memset_pattern4(p,&solid,stride*1920)
      // Un píxel en la intersección de cuatro celdas se reparte en cuartos.
      p.advanced(by:7*stride+7*4).storeBytes(of:UInt32(0xffff7828),as:UInt32.self)
    }
    return image
  }

  static func sample(_ image: CVPixelBuffer, _ i: Int, _ irregular: Bool) throws -> CMSampleBuffer {
    var desc: CMVideoFormatDescription?
    guard CMVideoFormatDescriptionCreateForImageBuffer(allocator:nil,imageBuffer:image,formatDescriptionOut:&desc)==noErr,
          let desc else { throw Failure.image }
    let delta = irregular ? (i%7)*2+(i >= 12 ? 2000 : 0) : 0
    var timing = CMSampleTimingInfo(duration:CMTime(value:1,timescale:30),
       presentationTimeStamp:CMTime(value:Int64(12345000+2000*i+delta),timescale:60000),decodeTimeStamp:.invalid)
    var frame: CMSampleBuffer?
    guard CMSampleBufferCreateReadyWithImageBuffer(allocator:nil,imageBuffer:image,formatDescription:desc,
      sampleTiming:&timing,sampleBufferOut:&frame)==noErr, let frame else { throw Failure.image }
    return frame
  }

  static func validation() throws {
    let image = try image(), folder = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
    try FileManager.default.createDirectory(at:folder,withIntermediateDirectories:false)
    defer { try? FileManager.default.removeItem(at:folder) }
    let reduced = try PairedCapture.reduce(image)
    guard reduced.count == 144*256*6 else { throw Failure.assertion }
    try reduced.withUnsafeBytes { data in
      let values = data.bindMemory(to:UInt16.self)
      for i in 0..<(144*256) {
        let extra = [0,1,144,145].contains(i) ? 85 : 0
        guard Int(values[3*i]) == 170*225+extra, Int(values[3*i+1]) == 120*225,
              Int(values[3*i+2]) == 40*225 else { throw Failure.assertion }
      }
    }
    do {
      let pair = try PairedCapture(movie:folder.appendingPathComponent("Toma.mov"))
      try expectFailure { try pair.sealSource() }
      try pair.record(image,at:0,decoded:false)
      try expectFailure { try pair.record(image,at:0,decoded:false) }
      try expectFailure { try pair.record(image,at:40,decoded:false) }
      try pair.record(image,at:0.033,decoded:false)
      try pair.sealSource()
      try expectFailure { try pair.record(image,at:0.066,decoded:false) }
      try expectFailure { try pair.record(image,at:0.009,decoded:true) }
      try pair.record(image,at:0,decoded:true)
      pair.cancel()
      try expectFailure { try pair.record(image,at:0.033,decoded:true) }
      guard !FileManager.default.fileExists(atPath:pair.url.path) else { throw Failure.assertion }
    }
    guard try FileManager.default.contentsOfDirectory(atPath:folder.path).isEmpty else { throw Failure.assertion }
    print("PASS · ponderación exacta, estados, reloj y descarte")
  }

  final class Signal: @unchecked Sendable {
    var value: Result<CaptureLab.Report,Error>?
    let ready = DispatchSemaphore(value:0)
  }

  static func write(_ folder: URL, count: Int, input: FileHandle? = nil) throws {
    try FileManager.default.createDirectory(at:folder,withIntermediateDirectories:false)
    let url = folder.appendingPathComponent("Toma.mov")
    let probe = try PairedCapture(movie:url)
    let take = try CaptureLab.Take(url:url,width:1080,height:1920,live:true,probe:probe)
    defer { take.cancel() }
    let fixed = try image()
    var total = 0.0
    for i in 0..<count {
      try autoreleasepool {
        var buffer = fixed
        if let input {
          let raw = input.readData(ofLength:162*288*4)
          buffer = try image(raw)
        }
        let frame = try sample(buffer,i,input == nil)
        let deadline = Date().addingTimeInterval(15)
        while !take.ready && i > 0 {
          guard Date() < deadline else { throw Failure.timeout }
          Thread.sleep(forTimeInterval:0.002)
        }
        let now = ProcessInfo.processInfo.systemUptime
        guard try take.push(frame) == .recorded else { throw Failure.record }
        total += ProcessInfo.processInfo.systemUptime-now
      }
    }
    let signal = Signal()
    take.finish { result in signal.value = result; signal.ready.signal() }
    guard signal.ready.wait(timeout:.now()+120) == .success, let value = signal.value else { throw Failure.timeout }
    let report = try value.get()
    guard report.matched == count, report.gaps == (input == nil && count > 12 ? 1 : 0),
          report.dropped == 0 && report.skipped == 0 else { throw Failure.record }
    try probe.finalize(report)
    try expectFailure { try probe.finalize(report) }
    print("PASS · pareja",count,"desfase ms",report.maxOffsetMS,"push ms/cuadro",1000*total/Double(count))
  }
}

#if os(iOS)
final class PairedCaptureTest: XCTestCase {
  func testPrecisionAndCancellation() throws { try PairChecks.validation() }
  func testCapture() throws {
    let folder = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
    defer { try? FileManager.default.removeItem(at:folder) }
    try PairChecks.write(folder,count:16)
  }
}
#else
@main struct PairedCaptureTest {
  static func main() throws {
    let args = CommandLine.arguments
    guard args.count >= 2 else { throw PairChecks.Failure.fixture }
    let folder = URL(fileURLWithPath:args[1],isDirectory:true)
    if args.count == 3, let count = Int(args[2]) {
      try PairChecks.write(folder,count:count,input:.standardInput)
    } else {
      try PairChecks.validation()
      try PairChecks.write(folder,count:32)
    }
  }
}
#endif

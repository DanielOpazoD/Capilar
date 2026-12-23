import AVFoundation
import Foundation

// Fantoma estático con textura. No lee fotos, videos ni entradas del usuario.
// Todas las combinaciones pasan por CaptureLab.Take, sin sustituir el códec.
@main
struct Camara386 {
  typealias D = DirectCapture
  enum Failure: Error { case frame, movie, pairing }
  struct Scene: Codable {
    let t90: Double
    let ceiling: Double
    let amplitude: Double
    let double: Bool
    let mbps: Int

    func residual(_ time: Double) -> Double {
      let u = time / t90
      // Mezcla de dos exponentes, ambas ponderadas para sumar exactamente 0,1 en u=1.
      let d =
        double
        ? 0.6 * pow(0.01, u) + 0.4 * pow(0.235, u)
        : pow(0.1, u)
      return max(1 - ceiling, d)
    }
  }

  final class Probe: CaptureLab.Probe, @unchecked Sendable {
    var result: Result<CaptureLab.Report, Error>?
    let ready = DispatchSemaphore(value: 0)
    let direct = D()
    var camera = [CaptureLab.Sample]()
    var movie = [CaptureLab.Sample]()
    func record(_ image: CVPixelBuffer, at time: Double, decoded: Bool) throws {
      if !decoded {
        direct.camera = D.Camera(
          seconds: 0.01, iso: 100, red: 1.1, green: 1, blue: 1.2, lens: 0.4, locked: true)
      }
      try direct.record(image, at: time, decoded: decoded)
      let sample = try CaptureLab.Sample.read(image, time: time)
      if decoded { movie.append(sample) } else { camera.append(sample) }
    }
    func sealSource() throws { try direct.sealSource() }
  }

  static func make(_ i: Int, _ run: Scene) throws -> CMSampleBuffer {
    var buffer: CVPixelBuffer?
    guard CVPixelBufferCreate(nil, 1080, 1920, kCVPixelFormatType_32BGRA, nil, &buffer) == 0,
      let image = buffer, CVPixelBufferLockBaseAddress(image, []) == 0
    else { throw Failure.frame }
    do {
      defer { CVPixelBufferUnlockBaseAddress(image, []) }
      let base = CVPixelBufferGetBaseAddress(image)!
      let stride = CVPixelBufferGetBytesPerRow(image)
      memset_pattern4_color(base, stride * 1920)
      // Los cuadros 0..29 son reposo y 30..59 compresión. El 60 es la retirada programada.
      let t = Double(i - 60) / 30
      let delta = i < 30 ? 0 : run.amplitude * run.residual(max(0, t))
      for y in 760..<1160 {
        let row = base.advanced(by: y * stride).assumingMemoryBound(to: UInt32.self)
        for x in 340..<740 {
          let a = x / 8
          let b = y / 8
          let n = ((a &* 73_498_107) ^ (b &* 19_349_663) ^ (a &* b &* 93_492_791))
          let texture = (n >> 12) & 31
          let dither = Double(((x &* 137) ^ (y &* 73) ^ (x &* y &* 109)) & 1023) / 1024
          let g = 108 + texture + Int(delta + dither)
          let r = 165 + texture
          row[x] = UInt32(0xff00_0000 + 65_536 * r + 256 * g + 72)
        }
      }
    }
    var format: CMVideoFormatDescription?
    guard
      CMVideoFormatDescriptionCreateForImageBuffer(
        allocator: nil, imageBuffer: image, formatDescriptionOut: &format) == 0, let format
    else { throw Failure.frame }
    var timing = CMSampleTimingInfo(
      duration: CMTime(value: 1, timescale: 30),
      presentationTimeStamp: CMTime(value: Int64(i + 100), timescale: 30), decodeTimeStamp: .invalid
    )
    var sample: CMSampleBuffer?
    guard
      CMSampleBufferCreateReadyWithImageBuffer(
        allocator: nil, imageBuffer: image, formatDescription: format, sampleTiming: &timing,
        sampleBufferOut: &sample) == 0, let sample
    else { throw Failure.frame }
    return sample
  }

  static func memset_pattern4_color(_ base: UnsafeMutableRawPointer, _ n: Int) {
    var pixel: UInt32 = 0xff98_7648
    memset_pattern4(base, &pixel, n)
  }

  struct Output: Encodable {
    let scene: Scene
    let pts, decoded: [Double]
    let sourceRG, movieRG: [[Double]]
    let bytes: Int
    let summary: D.Calibration
  }
  static func run(_ scene: Scene, _ out: URL) throws {
    let url = out.appendingPathComponent(UUID().uuidString + ".mov")
    defer { try? FileManager.default.removeItem(at: url) }
    let probe = Probe()
    let take = try CaptureLab.Take(
      url: url, width: 1080, height: 1920, bitrate: scene.mbps * 1_000_000, live: false,
      probe: probe)
    defer { take.cancel() }
    let count = 360
    for i in 0..<count {
      try autoreleasepool {
        let sample = try make(i, scene)
        let wait = Date()
        while !take.ready && i > 0 {
          guard Date().timeIntervalSince(wait) < 30 else { throw Failure.movie }
          Thread.sleep(forTimeInterval: 0.002)
        }
        guard try take.push(sample) == .recorded else { throw Failure.movie }
      }
    }
    take.finish {
      probe.result = $0
      probe.ready.signal()
    }
    guard probe.ready.wait(timeout: .now() + 90) == .success, let report = try probe.result?.get()
    else { throw Failure.movie }
    let q = try probe.direct.finish(report)
    guard q.pairs == count, q.maximumOffsetUS <= 4000, q.gaps == 0, q.unstable == 0,
      q.zones.allSatisfy({ $0.valid == count }), let summary = q.calibration
    else { throw Failure.pairing }
    func rg(_ samples: [CaptureLab.Sample]) -> [[Double]] {
      samples.map { s in s.colors.map { $0.x - $0.y } }
    }
    let row = Output(
      scene: scene, pts: probe.camera.map(\.time), decoded: probe.movie.map(\.time),
      sourceRG: rg(probe.camera), movieRG: rg(probe.movie), bytes: try Data(contentsOf: url).count,
      summary: summary)
    let name = "\(scene.t90)-\(scene.ceiling)-\(scene.amplitude)-\(scene.double)-\(scene.mbps)"
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys]
    try encoder.encode(row).write(to: out.appendingPathComponent(name + ".json"), options: .atomic)
    print(name)
  }
  static func main() throws {
    let out = URL(fileURLWithPath: CommandLine.arguments[1])
    for t in [6.4, 7.6] {
      for double in [false, true] {
        for a in [6.0, 18.0] {
          for ceiling in [1.0, 0.895] {
            for rate in [12, 2] {
              try autoreleasepool {
                try run(
                  Scene(t90: t, ceiling: ceiling, amplitude: a, double: double, mbps: rate), out)
              }
            }
          }
        }
      }
    }
  }
}

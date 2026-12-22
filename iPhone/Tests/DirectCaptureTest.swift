import AVFoundation
import Foundation

#if os(iOS)
  import XCTest
  @testable import Capilar
#endif

enum DirectChecks {
  typealias D = DirectCapture
  typealias O = D.Observation
  enum Failure: Error { case mismatch(String), encoding, fixture }
  static func check(_ ok: Bool, _ name: String) throws {
    if !ok { throw Failure.mismatch(name) }
  }

  static func reject(_ work: () throws -> Void) throws {
    do { try work() } catch is CaptureLab.Failure { return }
    throw Failure.mismatch("Se aceptó una pareja inválida")
  }

  static func settings(_ iso: Double = 100, locked: Bool = true) -> D.Camera {
    D.Camera(seconds: 0.01, iso: iso, red: 1.1, green: 1, blue: 1.2, lens: 0.4, locked: locked)
  }

  static func temporal() throws {
    try check(D.locations.count == 13 && D.locations[6] == .zero, "Centro")
    try check(settings().changes(from: settings(101)).stable, "ISO estable")
    try check(
      settings(110).changes(from: settings()).exposure && !settings(.nan).valid, "ISO variable")
    try check(!settings(100, locked: false).valid, "Bloqueo de cámara")
    let varied = D.Camera(
      seconds: 0.01, iso: 100, red: 1.2, green: 1, blue: 1.2, lens: 0.6, locked: true)
    let changes = varied.changes(from: settings())
    try check(
      changes.focus && changes.balance && !changes.exposure && !changes.stable, "Foco y balance")
    var weak = D.Changes()
    weak.add(-0.1, 0)
    weak.add(0.49, -0.25)
    weak.add(0.5, 0.375)
    weak.add(0.09, 0)
    try check(
      weak.weak == 2 && weak.weakInverted == 1 && weak.weakErased == 1 && weak.informative == 1
        && weak.attenuated == 1 && weak.comparable == 4, "Cambios débiles")
    func make(_ i: Int, lag: Int64 = 0, mode: Int = 0, speed: Double = 1) -> O {
      let time = Int64(i * 33333) + lag
      var colors = [D.RGB?](repeating: D.RGB(148 + Double(i) * speed, 98, 64), count: 13)
      if mode == 1 { colors[6] = nil }
      return O(
        us: time, shift: mode == 2 ? nil : .zero, quality: D.Quality(unconfirmed: mode == 3),
        values: colors)
    }
    let direct = (0...36).map { make($0) }
    let replay = (0...36).map { make($0, lag: 4000, speed: 0) }
    let r = try D.summarize(direct, replay, dropped: 0, skipped: 0)
    try check(
      r.short.informative > 0 && r.short.erased == r.short.informative
        && r.long.informative == 7 * 13 && r.long.attenuated == 7 * 13, "Señal perdida")
    try check(r.maximumOffsetUS == 4000 && r.qualified, "Desfase permitido")
    try check(r.zones[6].redError == 18 && r.zones[6].greenError == 0, "Niveles")
    let reverse = try D.summarize(
      direct, (0...36).map { make($0, speed: -1) }, dropped: 0, skipped: 0)
    try check(reverse.long.inverted == 7 * 13 && reverse.long.erased == 0, "Inversiones")
    let quiet = try D.summarize(replay, replay, dropped: 0, skipped: 0)
    try check(quiet.long.informative == 0 && !quiet.qualified, "Toma plana")
    try reject { _ = try D.summarize(direct, Array(replay.dropLast()), dropped: 0, skipped: 0) }
    for lag: Int64 in [4001, -1] {
      try reject {
        _ = try D.summarize(direct, (0...36).map { make($0, lag: lag) }, dropped: 0, skipped: 0)
      }
    }
    var duplicate = direct
    duplicate[3] = direct[2]
    try reject { _ = try D.summarize(duplicate, duplicate, dropped: 0, skipped: 0) }
    var gap = direct
    gap.remove(at: 20)
    let missed = try D.summarize(gap, gap, dropped: 1, skipped: 2)
    try check(missed.gaps == 1 && !missed.qualified && missed.long.comparable == 0, "Salto")
    for mode in 1...3 {
      var test = direct
      test[19] = make(19, mode: mode)
      let f = try D.summarize(test, test, dropped: 0, skipped: 0)
      try check(f.long.comparable == (mode == 1 ? 7 * 12 : 0), "No cruzar pérdidas")
      try check(f.zones[6].long.comparable == 0, "Recorte en centro")
    }
    let data = try JSONEncoder().encode(r)
    let parsed = try JSONDecoder().decode(D.Summary.self, from: data)
    try check(parsed.long.erased == r.long.erased, "JSON")
    let text = String(decoding: data, as: UTF8.self)
    for name in [
      "video", "decoded", "source", "exposure", "iso", "coordinates", "lens", "settings", "date",
      "timestamp", "values", "time", "t90",
    ] {
      try check(!text.contains("\"\(name)\""), "Privacidad de \(name)")
    }
    print("328 · Integridad temporal, recortes, bloqueos y privacidad verificados")
  }

  // Escena sintética con una textura trasladada, oclusión y cambio cromático.
  static func scene(_ i: Int, dx: Int = 0, dy: Int = 0, flat: Bool = false, pattern: Bool = false)
    throws -> CMSampleBuffer
  {
    var buffer: CVPixelBuffer?
    guard CVPixelBufferCreate(nil, 1080, 1920, kCVPixelFormatType_32BGRA, nil, &buffer) == 0,
      let image = buffer, CVPixelBufferLockBaseAddress(image, []) == 0
    else { throw Failure.fixture }
    do {
      defer { CVPixelBufferUnlockBaseAddress(image, []) }
      guard let ptr = CVPixelBufferGetBaseAddress(image)?.assumingMemoryBound(to: UInt32.self)
      else {
        throw Failure.fixture
      }
      let stride = CVPixelBufferGetBytesPerRow(image) / 4
      ptr.update(repeating: 0xff76_4225, count: stride * 1920)
      if !flat {
        for y in 710..<1210 {
          let row = ptr.advanced(by: y * stride)
          for x in 290..<790 {
            let a = (x - dx) / 8
            let b = (y - dy) / 8
            let n = ((a &* 73_498_107) ^ (b &* 19_349_663) ^ (a &* b &* 93_492_791))
            let texture = pattern ? 16 * (a % 2) : (n >> 12) & 31
            let g = 118 + texture - (i % 58) / 2
            let r = 152 + texture
            row[x] = UInt32(0xff00_0043 + 65536 * r + 256 * g)
          }
        }
      }
    }
    var format: CMVideoFormatDescription?
    guard
      CMVideoFormatDescriptionCreateForImageBuffer(
        allocator: nil, imageBuffer: image,
        formatDescriptionOut: &format) == 0, let format
    else { throw Failure.fixture }
    var timing = CMSampleTimingInfo(
      duration: CMTime(value: 1, timescale: 30),
      presentationTimeStamp: CMTime(value: Int64(100 + i), timescale: 30), decodeTimeStamp: .invalid
    )
    var sample: CMSampleBuffer?
    guard
      CMSampleBufferCreateReadyWithImageBuffer(
        allocator: nil, imageBuffer: image,
        formatDescription: format, sampleTiming: &timing, sampleBufferOut: &sample) == 0, let sample
    else {
      throw Failure.fixture
    }
    return sample
  }

  static func tracking() throws {
    let probe = D()
    let states = [
      (0, 0, false), (8, 4, false), (0, 0, true), (-12, 16, false), (0, 4, false), (64, 0, false),
    ]
    for replay in [false, true] {
      for (i, (x, y, lost)) in states.enumerated() {
        guard let image = CMSampleBufferGetImageBuffer(try scene(i, dx: x, dy: y, flat: lost))
        else {
          throw Failure.fixture
        }
        if !replay { probe.camera = settings(i == 4 ? 125 : 100) }
        try probe.record(image, at: Double(i) / 30, decoded: replay)
      }
      if !replay { try probe.sealSource() }
    }
    let fixed = (0..<states.count).map {
      CaptureLab.Sample(time: Double($0) / 30, colors: Array(repeating: .zero, count: 13))
    }
    let output = try probe.finish(CaptureLab.compare(fixed, fixed))
    try check(
      output.lost == 2 && output.unstable == 1 && output.exposureChanges == 1
        && output.zones[6].valid == 3, "Reaparición")
    try check(
      output.maximumShiftPixels == 20 && output.zones[6].greenError == 0, "Cambios de posición")
    try reject { try probe.sealSource() }
    for periodic in [true, false] {
      let failed = D()
      guard
        let image = CMSampleBufferGetImageBuffer(try scene(0, flat: !periodic, pattern: periodic))
      else {
        throw Failure.fixture
      }
      for replay in [false, true] {
        for i in fixed.indices {
          if !replay { failed.camera = settings() }
          try failed.record(image, at: Double(i) / 30, decoded: replay)
        }
        if !replay { try failed.sealSource() }
      }
      let summary = try failed.finish(CaptureLab.compare(fixed, fixed))
      try check(
        summary.lost == fixed.count && summary.maximumShiftPixels == nil
          && summary.zones[6].greenError == nil, "Textura ambigua")
    }
    print("328 · Oclusión, desplazamiento de 20 px y textura ambigua verificados")
  }

  final class Box: @unchecked Sendable {
    var result: Result<CaptureLab.Report, Error>?
    let ready = DispatchSemaphore(value: 0)
  }

  static func movie(fullLength: Bool = false) throws {
    let url = FileManager.default.temporaryDirectory.appendingPathComponent(
      UUID().uuidString + ".mov")
    defer { try? FileManager.default.removeItem(at: url) }
    let probe = D()
    let take = try CaptureLab.Take(url: url, width: 1080, height: 1920, live: false, probe: probe)
    defer { take.cancel() }
    var times = [Double]()
    let count = fullLength ? 1200 : 58
    for i in 0..<count {
      try autoreleasepool {
        let sample = try scene(i, dx: ((i % 58) / 8) * 4, dy: 4, flat: i == 9)
        let wait = Date()
        while !take.ready && i > 0 {
          guard Date().timeIntervalSince(wait) < 10 else { throw Failure.encoding }
          Thread.sleep(forTimeInterval: 0.002)
        }
        probe.camera = settings()
        let t = Date()
        guard try take.push(sample) == .recorded else { throw Failure.encoding }
        times.append(-t.timeIntervalSinceNow * 1000)
      }
    }
    if fullLength {
      let status = try take.push(scene(count))
      try check(status == .limit, "Límite de 40 s")
    }
    let box = Box()
    take.finish {
      box.result = $0
      box.ready.signal()
    }
    guard box.ready.wait(timeout: .now() + 60) == .success, let result = box.result else {
      throw Failure.encoding
    }
    let s = try probe.finish(result.get())
    try check(
      s.pairs == count && s.lost == 1 && s.unstable == 0 && s.gaps == 0 && s.maximumOffsetUS <= 4000,
      "Sincronización del MOV")
    try check(
      s.zones.count == 13 && s.short.comparable > 0 && s.long.comparable == (count - 40) * 13
        && s.long.informative == s.long.comparable && s.maximumShiftPixels == 28, "Soporte del MOV")
    #if os(macOS)
      if let destination = ProcessInfo.processInfo.environment["CAPILAR_328_RESUMEN_SINTETICO"] {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        try encoder.encode(s).write(to: URL(fileURLWithPath: destination), options: .withoutOverwriting)
      }
    #endif
    print(
      "328 ·", count, "pares a 1080p · perdidos por textura", s.lost, "· desfase µs", s.maximumOffsetUS,
      "· cambios 1 s", s.long.informative, "· error", s.long.meanAbsoluteError ?? -1,
      "· mediana push ms", times.sorted()[times.count / 2])
  }
}

#if os(iOS)
  final class DirectCaptureTest: XCTestCase {
    func testIntervals() throws { try DirectChecks.temporal() }
    func testTracking() throws { try DirectChecks.tracking() }
    func testMovie() throws { try DirectChecks.movie() }
  }
#else
  @main struct DirectCaptureTest {
    static func main() {
      do {
        try DirectChecks.temporal()
        try DirectChecks.tracking()
        try DirectChecks.movie(fullLength: CommandLine.arguments.contains("--completa"))
      } catch {
        print("Fallo 328", error)
        exit(1)
      }
    }
  }
#endif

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
    let expected: [D.Shift] = [
      .init(0, -108),
      .init(-54, -54), .init(0, -54), .init(54, -54),
      .init(-108, 0), .init(-54, 0), .zero, .init(54, 0), .init(108, 0),
      .init(-54, 54), .init(0, 54), .init(54, 54),
      .init(0, 108),
    ]
    try check(D.locations == expected, "Posición y orden de las 13 zonas")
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
        values: colors, local: Array(repeating: .found(.zero), count: 13))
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
    let series = try JSONDecoder().decode(D.Signal.self, from: r.data(for: .signal))
    try check(series.schema == "capilar-signal-450" && series.pixelsPerZone == 729
      && series.frames.count == direct.count && series.originUSByZone == [Int64?](repeating: 0, count: 13)
      && series.maximumOffsetUS == 4000, "Cabecera de la serie")
    for (i, frame) in series.frames.enumerated() {
      try check(frame.cameraUS == direct[i].us && frame.movieUS == replay[i].us
        && !frame.gap && frame.issues.isEmpty && frame.zones.count == 13
        && frame.zones.allSatisfy {
          $0.status == .paired && $0.camera == [729 * i, 0, 0] && $0.movie == [0, 0, 0]
        }, "Señal directa preservada ante una pérdida total en el MOV")
    }
    try check(missed.signal?.frames.filter(\.gap).map(\.cameraUS) == [direct[21].us]
      && missed.signal?.dropped == 1 && missed.signal?.skipped == 2, "Salto y descartes explícitos")
    let clipped = try D.summarize(
      [make(0, mode: 1), make(1, speed: 1.0 / 729), make(2), make(3, mode: 1)],
      [make(0), make(1, mode: 1), make(2, speed: 0), make(3, mode: 1)], dropped: 0, skipped: 0)
    guard let trace = clipped.signal else { throw Failure.encoding }
    let center = trace.frames.map { $0.zones[6] }
    try check(trace.originUSByZone[6] == 33333 && trace.originUSByZone[0] == 0
      && center.map(\.status) == [.cameraClipped, .movieClipped, .paired, .bothClipped]
      && center[0].camera == nil && center[0].movie == nil
      && center[1].camera == [0, 0, 0] && center[1].movie == nil
      && center[2].camera == [1457, 0, 0] && center[2].movie == [-1, 0, 0]
      && center[3].camera == nil && center[3].movie == nil,
      "Origen por zona, precisión de un píxel y recortes asimétricos")
    try reject {
      _ = try D.summarize([make(0), make(1, speed: .nan)],
                          [make(0), make(1, mode: 1)], dropped: 0, skipped: 0)
    }
    let flagged = [make(0), make(1, mode: 2), make(2, mode: 3)]
    let diagnostics = try D.summarize(flagged, flagged, dropped: 0, skipped: 0)
    try check(diagnostics.signal?.frames.map(\.issues) == [[], ["lost"], ["unconfirmed"]]
      && diagnostics.signal?.frames.dropFirst().allSatisfy {
        $0.zones.allSatisfy { $0.camera == nil && $0.movie == nil }
      } == true, "Sin color exportado con cámara o registro inciertos")
    let data = try r.data(for: .summary)
    let parsed = try JSONDecoder().decode(D.Summary.self, from: data)
    try check(parsed.long.erased == r.long.erased, "JSON")
    try check(parsed.calibration == nil && parsed.signal == nil, "El resumen 334 excluye toda serie")
    if (try? parsed.data(for: .signal)) != nil { throw Failure.mismatch("Serie ausente") }
    guard r.calibration != nil else { throw Failure.encoding }
    let encoded = try r.data(for: .calibration)
    try check(!String(decoding: encoded, as: UTF8.self).contains("cameraUS"),
              "La calibración excluye toda serie por cuadro")
    let temporal = try JSONDecoder().decode(D.Calibration.self, from: encoded)
    try check(temporal.schema == "capilar-calibration-340" && temporal.windowMS == 250,
              "Versión temporal")
    try check(temporal.bins.count == 4 * 13 && temporal.bins.allSatisfy {
      (1...13).contains($0.zone) && (1...4).contains($0.block) && $0.count >= 3
        && $0.cameraDelta == [8, 0, 0] && $0.movieDelta == [0, 0, 0]
        && $0.meanAbsoluteLoss == [8, 0, 0]
    }, "Cambio temporal y pérdida por canal")
    // Al faltar el cuadro 20, el 28 puede emparejarse con el 21 (233 ms).
    let afterGap = missed.calibration?.bins.filter { $0.block == 3 } ?? []
    try check(afterGap.count == 13 && afterGap.allSatisfy { $0.count == 3 },
              "No unir ventanas tras salto")
    let brief = try D.summarize(Array(direct.prefix(10)), Array(replay.prefix(10)), dropped: 0, skipped: 0)
    try check(brief.calibration == nil, "Dos pares no constituyen una ventana")
    let text = String(decoding: data, as: UTF8.self)
    for name in [
      "video", "decoded", "source", "exposure", "iso", "coordinates", "lens", "settings", "date",
      "timestamp", "values", "time", "t90", "frames", "signal", "originUSByZone", "bins",
    ] {
      try check(!text.contains("\"\(name)\""), "Privacidad de \(name)")
    }
    // La exposición proporcional preserva la cromaticidad en este ejemplo.
    let rising: [O] = direct.enumerated().map { i, sample in
      let value = Double(i + 50)
      return O(
        us: sample.us, shift: .zero, quality: sample.quality,
        values: Array(repeating: D.RGB(2 * value, value, value), count: 13), local: sample.local)
    }
    let normalized = try D.summarize(rising, replay, dropped: 0, skipped: 0)
    try check(
      normalized.long.meanAbsoluteChromaError == 0
        && normalized.zones[6].short.meanAbsoluteChromaError == 0
        && normalized.long.meanAbsoluteError == 30, "Escala de cromaticidad")
    var mismatched = direct
    mismatched[12] = O(
      us: direct[12].us, shift: .zero, quality: direct[12].quality,
      values: direct[12].values, local: [])
    try reject { _ = try D.summarize(mismatched, direct, dropped: 0, skipped: 0) }
    try reject { _ = try D.summarize(mismatched, mismatched, dropped: 0, skipped: 0) }
    #if os(macOS)
      let legacy = URL(fileURLWithPath: "Research/Ciclos324/DirectaSintetica.json")
      if FileManager.default.fileExists(atPath: legacy.path) {
        let old = try JSONDecoder().decode(D.Summary.self, from: Data(contentsOf: legacy))
        try check(
          old.trackingVersion == nil && old.zones.allSatisfy { $0.local == nil }
            && old.long.meanAbsoluteChromaError == nil && old.pairs == 1200,
          "Lectura del resumen histórico")
      }
    #endif
    print("334 · Integridad temporal, cromaticidad, recortes, bloqueos y privacidad verificados")
  }

  // Escena sintética con una textura trasladada, oclusión y cambio cromático.
  static func scene(
    _ i: Int, dx: Int = 0, dy: Int = 0, flat: Bool = false, pattern: Bool = false,
    deform: Bool = false, boundary: Bool = false,
    displacement: D.Shift? = nil, rulerReference: Bool = false, greenLoss: Double? = nil
  )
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
        let units = Int(((greenLoss ?? 0) * 729).rounded())
        for y in 710..<1210 {
          let row = ptr.advanced(by: y * stride)
          for x in 290..<790 {
            var tx = x - dx
            var ty = y - dy
            var stripe = false
            if deform {
              let cx = tx - 540
              let cy = ty - 960
              let phase = i % 58
              if abs(cx) <= 28 && abs(cy + 108) <= 28 && (10...36).contains(phase) {
                tx -= boundary ? 12 : 6
                ty -= 4
              } else if abs(cx + 108) <= 28 && abs(cy) <= 28 && (12...47).contains(phase) {
                tx += 8
              } else if abs(cx - 108) <= 29 && abs(cy) <= 29 && (25...30).contains(phase) {
                row[x] = 0xff89_6644
                continue
              } else if abs(cx) <= 29 && abs(cy - 108) <= 29 {
                stripe = true
              }
            }
            let ruler = displacement != nil && abs(tx - 540) <= 28 && abs(ty - 852) <= 28
            if let displacement, ruler {
              tx -= displacement.x
              ty -= displacement.y
            }
            let a = tx / 8
            let b = ty / 8
            let n = ((a &* 73_498_107) ^ (b &* 19_349_663) ^ (a &* b &* 93_492_791))
            let texture =
              stripe ? 16 * (((tx + 2) / 4) % 2) : pattern ? 16 * (a % 2) : (n >> 12) & 31
            var g = 118 + texture - (i % 58) / 2
            if greenLoss != nil {
              // Cada región de 27 × 27 contiene exactamente una visita a
              // cada residuo. Representa fracciones de nivel con BGRA de 8 bits.
              let rank = ((tx % 27 + 27 * (ty % 27)) * 223) % 729
              g = 118 + texture - units / 729 - (rank < units % 729 ? 1 : 0)
            }
            if let displacement, ruler, rulerReference {
              // Solo en la lectura de comparación, después de fijar el
              // registro. Guarda el error sin corregir en los mismos pares.
              g += abs(displacement.x) + abs(displacement.y)
            }
            let r = ruler ? (rulerReference ? 128 : 128 + tx - 540) : 152 + texture
            let blue = ruler ? (rulerReference ? 128 : 128 + ty - 852) : 67
            row[x] = UInt32(0xff00_0000 + 65536 * r + 256 * g + blue)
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
      try check(summary.signal == nil, "Sin serie si no existe ninguna zona válida")
      try check(
        summary.lost == fixed.count && summary.maximumShiftPixels == nil
          && summary.zones[6].greenError == nil, "Textura ambigua")
    }
    let local = D()
    let phases = [0, 11, 25, 40]
    for replay in [false, true] {
      for (index, phase) in phases.enumerated() {
        let sample = try scene(phase, deform: true, boundary: true)
        guard let image = CMSampleBufferGetImageBuffer(sample) else { throw Failure.fixture }
        if !replay { local.camera = settings() }
        try local.record(image, at: Double(index) / 30, decoded: replay)
      }
      if !replay { try local.sealSource() }
    }
    let frames = Array(fixed.prefix(phases.count))
    let signals = try local.finish(CaptureLab.compare(frames, frames))
    try check(
      signals.zones[0].local?.edge == 2 && signals.zones[0].valid == 2
        && signals.zones[8].local?.weakTexture == 1 && signals.zones[8].valid == 3
        && signals.zones[6].valid == 4 && signals.zones[12].local?.ambiguous == 4,
      "Sin extrapolación en el borde y sin arrastrar otras zonas")
    print("334 · Oclusión, desplazamiento de 20 px, límite local y textura ambigua verificados")
  }

  // El registro usa verde. En una escena distinta del ensayo MOV, se
  // codifica la posición real como una rampa en rojo y azul. La segunda
  // lectura plana permite medir el error espacial sin mostrar trayectorias.
  static func sweep() throws {
    let all = (-8...8).flatMap { y in (-8...8).map { x in D.Shift(x, y) } }
    for even in [true, false] {
      let moves =
        [D.Shift.zero]
        + all.filter {
          $0 != .zero && (($0.x % 2 == 0 && $0.y % 2 == 0) == even)
        }
      let probe = D()
      for replay in [false, true] {
        for (i, delta) in moves.enumerated() {
          try autoreleasepool {
            let sample = try scene(i, displacement: delta, rulerReference: replay)
            guard let image = CMSampleBufferGetImageBuffer(sample) else { throw Failure.fixture }
            if !replay { probe.camera = settings() }
            try probe.record(image, at: Double(i) / 30, decoded: replay)
          }
        }
        if !replay { try probe.sealSource() }
      }
      let frames = moves.indices.map {
        CaptureLab.Sample(time: Double($0) / 30, colors: Array(repeating: .zero, count: 13))
      }
      let s = try probe.finish(CaptureLab.compare(frames, frames))
      let z = s.zones[0]
      guard let x = z.redError, let y = z.blueError, let before = z.greenError,
        z.valid > 1
      else { throw Failure.fixture }
      let factor = Double(z.valid) / Double(z.valid - 1)
      print(
        "334 · Barrido", even ? "par" : "fuera de rejilla", "· aceptados", z.valid - 1,
        "de", moves.count - 1, "· error por eje px", x * factor, y * factor,
        "· media de los dos ejes con registro común", before * factor / 2,
        "· local", (x + y) * factor / 2)
      try check(
        s.lost == 0 && s.maximumShiftPixels == 0 && s.zones[6].valid == moves.count,
        "Barrido sin perder el centro")
      try check(x + y < before, "Mejora sobre el desplazamiento común en los mismos pares")
      if even {
        try check(z.valid == moves.count && x == 0 && y == 0, "Desplazamientos pares")
      } else {
        try check(x * factor <= 1 && y * factor <= 1, "Desplazamientos fuera de rejilla")
      }
    }
  }

  final class Box: @unchecked Sendable {
    var result: Result<CaptureLab.Report, Error>?
    let ready = DispatchSemaphore(value: 0)
  }

  static func roundTrip(
    count: Int, inspect: ((D, CaptureLab.Report) throws -> Void)? = nil,
    generate: (Int) throws -> CMSampleBuffer
  ) throws -> (D.Summary, [Double]) {
    let url = FileManager.default.temporaryDirectory.appendingPathComponent(
      UUID().uuidString + ".mov")
    defer { try? FileManager.default.removeItem(at: url) }
    let probe = D()
    let take = try CaptureLab.Take(url: url, width: 1080, height: 1920, live: false, probe: probe)
    defer { take.cancel() }
    var times = [Double]()
    for i in 0..<count {
      try autoreleasepool {
        let sample = try generate(i)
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
    if count == 1200 {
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
    let report = try result.get()
    let summary = try probe.finish(report)
    try inspect?(probe, report)
    return (summary, times)
  }

  #if os(macOS)
    // Prueba óptica aislada, con amplitud, origen y centro conocidos.
    // La regla de seis cuadros ilustra el efecto del códec sin entrenar ni
    // ejecutar el modelo de decisión de la aplicación.
    static func slow() throws {
      let durations = [6.0, 7.5, 8.5, 7.5]
      let amplitude = 8.0
      let (summary, _) = try roundTrip(count: 1200) { i in
        let seconds = Double(i % 300) / 30
        let level = 1 - pow(10, -seconds / durations[i / 300])
        let capped = i >= 900 ? min(0.89, level) : level
        return try scene(i, greenLoss: amplitude * capped)
      }
      guard let signal = summary.signal else { throw Failure.fixture }
      if let destination = ProcessInfo.processInfo.environment["CAPILAR_450_LENTO"] {
        try summary.data(for: .signal).write(
          to: URL(fileURLWithPath: destination), options: .withoutOverwriting)
      }
      for j in durations.indices {
        let frames = signal.frames[(300 * j)..<(300 * j + 300)]
        let center = frames.map { $0.zones[6] }
        try check(center.allSatisfy { $0.status == .paired }, "Centro continuo")
        func crossing(_ key: KeyPath<D.Signal.Sample, [Int]?>) throws -> Double? {
          guard let start = center[0][keyPath: key] else { throw Failure.fixture }
          var sustained = 0
          for (k, sample) in center.enumerated() {
            guard let value = sample[keyPath: key] else { throw Failure.fixture }
            let change = Double(start[1] - value[1]) / 729
            sustained = change >= 0.90 * amplitude ? sustained + 1 : 0
            if sustained == 6 { return Double(k - 5) / 30 }
          }
          return nil
        }
        let camera = try crossing(\.camera)
        let movie = try crossing(\.movie)
        if j == 3 {
          try check(camera == nil, "Sin cruce directo al detenerse en 89 %")
        } else {
          try check(abs((camera ?? -1) - durations[j]) <= 1.0 / 30 + 1e-6, "T90 de rampa directa")
        }
        func label(_ t: Double?) -> String { t.map { String(format: "%.3f s", $0) } ?? "sin cruce" }
        print("450 · referencia", j == 3 ? "detención 89 %" : label(durations[j]),
              "· directo", label(camera), "· MOV", label(movie))
      }
    }
  #endif

  static func movie(fullLength: Bool = false, deform: Bool = false) throws {
    let count = fullLength ? 1200 : 58
    let (s, times) = try roundTrip(count: count) { i in
      try scene(i, dx: ((i % 58) / 8) * 4, dy: 4, flat: i == 9, deform: deform)
    }
    try check(
      s.pairs == count && s.lost == 1 && s.unstable == 0 && s.gaps == 0
        && s.maximumOffsetUS <= 4000,
      "Sincronización del MOV")
    try check(
      s.zones.count == 13 && s.short.comparable > 0 && s.long.informative == s.long.comparable
        && s.maximumShiftPixels == 28 && s.trackingVersion == 334, "Soporte del MOV")
    guard let series = s.signal else { throw Failure.fixture }
    try check(series.frames.count == count && series.frames[9].issues == ["lost"]
      && series.frames[9].zones.allSatisfy { $0.status == .lost && $0.camera == nil }
      && series.frames.filter(\.gap).count == s.gaps, "Cronología con seguimiento interrumpido")
    for z in s.zones.indices {
      let pairs = series.frames.filter { $0.zones[z].status == .paired }
      try check(pairs.count == s.zones[z].valid, "Correspondencia con el informe 334")
    }
    if deform {
      try check(series.originUSByZone[12] == nil
        && series.frames[25].zones[8].camera == nil
        && series.frames[25].zones[6].camera != nil, "Pérdidas locales independientes")
      let phases = (0..<count).map { $0 % 58 }
      let hidden = phases.filter { (25...30).contains($0) }.count
      let top = s.zones[0]
      let left = s.zones[4]
      let right = s.zones[8]
      let bottom = s.zones[12]
      print(
        "334 · Correcciones zona 1 y 5", top.local?.corrected ?? -1, left.local?.corrected ?? -1,
        "· rechazos zona 9", count - 1 - right.valid, "· ambigüedad zona 13",
        bottom.local?.ambiguous ?? -1)
      try check(
        top.local?.corrected == phases.filter { (10...36).contains($0) }.count
          && top.local?.maximumResidualPixels == hypot(6.0, 4.0), "Traslación de zona superior")
      try check(
        left.local?.corrected == phases.filter { (12...47).contains($0) }.count
          && left.local?.maximumResidualPixels == 8, "Traslación de zona izquierda")
      try check(
        right.valid == count - 1 - hidden
          && (right.local?.weakTexture ?? -1) + (right.local?.mismatch ?? -1) == hidden
          && right.clipped == 0, "Oclusión local")
      try check(
        bottom.local?.ambiguous == count - 1 && bottom.valid == 0,
        "Patrón repetido localmente")
      try check(
        s.zones[6].valid == count - 1 && s.zones[6].local?.corrected == 0,
        "Centro estable")
      let validRight = (30..<count).filter { end in
        (end - 30...end).allSatisfy { $0 != 9 && !(25...30).contains($0 % 58) }
      }.count
      try check(
        right.long.comparable == validRight && s.long.comparable == (count - 40) * 11 + validRight,
        "No unir ventanas de zonas ocluidas")
    } else {
      try check(
        s.long.comparable == (count - 40) * 13 && s.zones.allSatisfy { $0.local?.corrected == 0 },
        "Compatibilidad con traslación pura")
    }
    for z in s.zones {
      guard let q = z.local else { throw Failure.fixture }
      try check(
        q.tested == q.tracked + q.weakTexture + q.ambiguous + q.mismatch + q.edge
          && q.tracked == z.valid + z.clipped && q.tested == count - 1,
        "Partición de la cobertura")
    }
    #if os(macOS)
      if let destination = ProcessInfo.processInfo.environment["CAPILAR_450_SINTETICO"] {
        try s.data(for: .signal).write(
          to: URL(fileURLWithPath: destination), options: .withoutOverwriting)
      }
      if let destination = ProcessInfo.processInfo.environment["CAPILAR_340_SINTETICO"] {
        guard let calibration = s.calibration else { throw Failure.fixture }
        try JSONEncoder().encode(calibration).write(
          to: URL(fileURLWithPath: destination), options: .withoutOverwriting)
      }
      if let destination = ProcessInfo.processInfo.environment["CAPILAR_328_RESUMEN_SINTETICO"] {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        try encoder.encode(s).write(
          to: URL(fileURLWithPath: destination), options: .withoutOverwriting)
      }
    #endif
    print(
      "334 ·", count, "pares a 1080p · perdidos por textura", s.lost, "· desfase µs",
      s.maximumOffsetUS,
      "· cambios 1 s", s.long.informative, "· error", s.long.meanAbsoluteError ?? -1,
      "· cromaticidad pp", s.long.meanAbsoluteChromaError ?? -1,
      "· mediana push ms", times.sorted()[times.count / 2], "· p95 ms",
      times.sorted()[times.count * 95 / 100])
  }
}

#if os(iOS)
  final class DirectCaptureTest: XCTestCase {
    func testIntervals() throws { try DirectChecks.temporal() }
    func testTracking() throws { try DirectChecks.tracking() }
    func testMovie() throws { try DirectChecks.movie() }
    func testDeformedMovie() throws { try DirectChecks.movie(deform: true) }
  }
#else
  @main struct DirectCaptureTest {
    static func main() {
      do {
        if CommandLine.arguments.contains("--transfer564") {
          try TransferSignal564.run()
          return
        }
        if CommandLine.arguments.contains("--reto564") {
          try StressSignal564.run()
          return
        }
        if CommandLine.arguments.contains("--pares564") {
          try DirectChecks.series564()
          return
        }
        try DirectChecks.sensors570()
        if CommandLine.arguments.contains("--solo570") { return }
        try DirectChecks.ring568()
        if CommandLine.arguments.contains("--solo568") { return }
        try DirectChecks.reference564()
        try DirectChecks.direct564()
        try DirectChecks.paired564()
        try DirectChecks.flat564()
        if CommandLine.arguments.contains("--solo564") { return }
        try DirectChecks.temporal()
        try DirectChecks.tracking()
        if CommandLine.arguments.contains("--lentos") { try DirectChecks.slow() }
        if CommandLine.arguments.contains("--barrido") { try DirectChecks.sweep() }
        try DirectChecks.movie(
          fullLength: CommandLine.arguments.contains("--completa"),
          deform: CommandLine.arguments.contains("--deformar"))
      } catch {
        print("Fallo 334", error)
        exit(1)
      }
    }
  }
#endif

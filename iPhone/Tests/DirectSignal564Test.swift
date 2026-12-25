import AVFoundation
import Foundation

#if os(iOS)
  import XCTest
  @testable import Capilar
#endif

extension DirectChecks {
  static func direct564() throws {
    let take = DirectSignal564.Take()
    let count = 390
    var costs = [Double]()
    for i in 0..<count {
      if i == 167 {
        take.noteDrop()
        continue
      }
      try autoreleasepool {
        let green = i < 120 ? 7 : 7 * (1 - pow(10, -Double(i - 120) / 210))
        let sample = try scene(
          i, dx: i >= 120 ? 8 : 0, dy: i >= 120 ? 4 : 0,
          flat: (60..<120).contains(i), greenLoss: green)
        let start = Date()
        let saved = try take.push(sample, camera: settings(i == 251 ? 110 : 100))
        costs.append(-start.timeIntervalSinceNow * 1000)
        try check(saved, "No se guardó el cuadro directo")
      }
    }
    try check(take.count == count - 1, "Cantidad de cuadros")
    try check(try !take.push(scene(1200), camera: settings()), "Límite de 40 s")
    let signal = try take.finish()
    try reject { _ = try take.finish() }
    try reject { _ = try take.push(scene(count), camera: settings()) }
    try check(
      signal.path == .camera && signal.readyCount == 13 && signal.frames.count == count - 1,
      "Toma sin película")
    try check(
      signal.dropped == 1 && signal.gaps == 1 && signal.skipped == 0
        && signal.frames.filter(\.gap).map(\.cameraUS) == [5_600_000], "Cuadro ausente explícito")
    try check(
      signal.frames[0].cameraUS == 0
        && signal.frames[0].zones.allSatisfy {
          $0.status == .direct && $0.camera == [0, 0, 0] && $0.movie == nil
        }, "Reposo por zona")
    try check(
      signal.frames[60..<120].allSatisfy {
        $0.zones.allSatisfy {
          $0.status == .lost && $0.camera == nil
        }
      }, "No interpolar la compresión")
    try check(
      signal.frames[250].issues == ["exposure"]
        && signal.frames[250].zones.allSatisfy {
          $0.status == .unstable && $0.camera == nil
        }, "Excluir cambios de exposición")
    let center = signal.frames[120].zones[6]
    try check(
      center.status == .direct && (center.camera?[0] ?? 0) < -0.5,
      "Reencontrar tejido tras la oclusión")
    try check(
      signal.changes.weak > 0 && signal.changes.paired == 0
        && signal.frames.allSatisfy { $0.movieUS == nil && $0.zones.count == 13 },
      "Cambios débiles sin referencia de MOV")
    let data = try signal.data()
    let decoded = try JSONDecoder().decode(DirectSignal564.self, from: data)
    try check(
      decoded.schema == "capilar-direct-564" && decoded.frames.count == count - 1,
      "Contrato de señal directa")
    let text = String(decoding: data, as: UTF8.self)
    for key in [
      "shift", "rgb", "origin", "lens", "position", "values", "date", "t90", "settings", "iso",
      "absolute", "texture", "timestamp", "movie", "movieUS",
    ] {
      try check(!text.contains("\"\(key)\""), "Privacidad de \(key)")
    }
    #if os(macOS)
      if let destination = ProcessInfo.processInfo.environment["CAPILAR_564_SINTETICO"] {
        try data.write(to: URL(fileURLWithPath: destination), options: .withoutOverwriting)
      }
    #endif
    print(
      "564 ·", take.count, "cuadros directos 1080p · zonas", signal.readyCount,
      "· cambios débiles", signal.changes.weak, "· p95 ms", costs.sorted()[costs.count * 95 / 100],
      "· bytes", data.count)
  }
}

#if os(iOS)
  final class DirectSignal564Test: XCTestCase {
    func testReference() throws { try DirectChecks.reference564() }
    func testStaticControl() throws { try DirectChecks.flat564() }
    func testPairedReference() throws { try DirectChecks.paired564() }
    func testDirectBuffer() throws { try DirectChecks.direct564() }
  }
#endif

extension DirectChecks {
  static func reference564() throws {
    typealias S = DirectSignal564
    func make(_ i: Int, factor: Double = 1, special: Bool = false) -> O {
      let value = Double(max(0, i - 30)) * 0.032 * factor
      var colors = (0..<13).map { D.RGB?(D.RGB(Double(130 + $0) + value, 100, 75)) }
      var local = [D.Match](repeating: .found(.zero), count: 13)
      if special {
        // Referencias inestables, incompletas, ocluidas y contaminadas por un único destello.
        if i == 0 { colors[0] = D.RGB(232, 104, 190) }
        if i < 30 { local[1] = .weakTexture }
        if (15..<30).contains(i) { colors[2] = D.RGB(185, 90, 70) }
        if i < 15 { colors[3] = nil }
        if i == 39 { colors[6] = nil }
        if i == 40 { local[4] = .ambiguous }
        if i == 41 { local[5] = .edge }
        if i == 42 { local[7] = .mismatch }
        if i == 43 { colors[8] = D.RGB(.nan, 90, 70) }
      }
      return O(
        us: Int64((Double(i) * 1_000_000 / 30).rounded()), shift: .zero, quality: D.Quality(),
        values: colors, local: local)
    }
    let d = (0..<60).map { make($0) }
    let bad = (0..<60).map { make($0, special: true) }
    let test = try S.make(bad, dropped: 0)
    let refs = test.references
    try check(
      test.readyCount == 10 && refs[0].state == .ready && refs[0].mad == 0
        && test.frames[1].zones[0].camera == [0, 0, 0], "El destello inicial no fija la referencia")
    try check(
      refs[1].state == .missing && refs[2].state == .unstable && refs[3].state == .missing,
      "No rescatar un reposo dudoso con la cola")
    try check(
      test.frames[59].zones[1...3].allSatisfy { $0.status == .noReference && $0.camera == nil },
      "Nunca proyectar una zona sobre su vecina")
    try check(
      test.frames[39].zones[6].status == .cameraClipped
        && test.frames[40].zones[4].status == .ambiguous && test.frames[41].zones[5].status == .edge
        && test.frames[42].zones[7].status == .mismatch && test.frames[43].zones[8].camera == nil,
      "Estados de señal y rechazo de valores no finitos")
    let missing = try S.make(Array(d.prefix(14)), dropped: 0)
    try check(missing.readyCount == 0, "Serie demasiado breve")
    try reject { _ = try missing.data() }
    // El MOV puede borrar, invertir o amplificar un cambio. Ninguna de las tres
    // posibilidades modifica lo observado en cámara o sus referencias.
    let origin = try S.make(d, dropped: 0)
    var withMovie: [S] = []
    for factor in [0.0, -1, 1, 2] {
      let movie = (0..<60).map { make($0, factor: factor) }
      let pair = try S.make(d, movie: movie, dropped: 0)
      try check(
        pair.changes.paired > 0 && pair.changes.paired == pair.changes.weak
          && pair.changes.windows == origin.changes.windows, "Comparación de la misma ventana")
      for i in d.indices {
        try check(
          pair.frames[i].zones.map(\.camera) == origin.frames[i].zones.map(\.camera),
          "La vía directa es independiente del MOV")
      }
      withMovie.append(pair)
    }
    let all = withMovie[0].changes.paired
    try check(
      withMovie[0].changes.erased == all && withMovie[1].changes.inverted == all
        && withMovie[2].changes.preserved == all && withMovie[3].changes.preserved == 0,
      "Cambios débiles borrados, invertidos, conservados y amplificados")
    var clipped = d
    var values = d[40].values
    values[6] = nil
    clipped[40] = O(
      us: d[40].us, shift: .zero, quality: D.Quality(), values: values, local: d[40].local)
    let partial = try S.make(d, movie: clipped, dropped: 0)
    let sample = partial.frames[40].zones[6]
    try check(
      sample.status == .movieClipped && sample.camera != nil && sample.movie == nil
        && partial.changes.weak == all && partial.changes.paired < all,
      "No propagar un recorte del MOV")
    let gap = try S.make(d, dropped: 1, interruptions: [40])
    try check(
      gap.gaps == 1 && gap.frames[40].gap && gap.changes.windows < origin.changes.windows,
      "No cruzar un salto aun con marcas contiguas")
    var duplicate = d
    duplicate[39] = duplicate[40]
    try reject { _ = try S.make(duplicate, dropped: 0) }
    try reject { _ = try S.make(d, movie: duplicate, dropped: 0) }
    try reject { _ = try S.make(d, movie: [], dropped: 0) }
    try reject { _ = try S.make(d, dropped: 0, skipped: 1) }
    try reject { _ = try S.make(d, dropped: -1) }
    var damaged = d
    damaged[0] = O(us: 0, shift: .zero, quality: D.Quality(), values: [], local: [])
    try reject { _ = try S.make(damaged, dropped: 0) }
    print("564 · Medianas, cobertura temporal, precisión, privacidad y cambios débiles verificados")
  }

  static func paired564() throws {
    _ = try roundTrip(
      count: 75,
      inspect: { probe, report in
        let signal = try DirectSignal564.make(
          probe.source, movie: probe.replay,
          dropped: report.dropped, skipped: report.skipped)
        try check(
          signal.readyCount == 13 && signal.path == .paired && signal.frames.count == 75
            && signal.changes.paired > 0 && signal.frames[40].zones[6].movie != nil
            && signal.frames.allSatisfy { $0.movieUS != nil }, "Comparación nativa BGRA y H.264")
        print(
          "564 · H.264 1080p · cambios débiles comparables", signal.changes.paired,
          "· conservados", signal.changes.preserved, "· casi borrados", signal.changes.erased,
          "· invertidos", signal.changes.inverted)
        #if os(macOS)
          if let destination = ProcessInfo.processInfo.environment["CAPILAR_564_PAR_SINTETICO"] {
            try signal.data().write(
              to: URL(fileURLWithPath: destination), options: .withoutOverwriting)
          }
        #endif
      },
      generate: { i in try scene(i, greenLoss: Double(max(0, i - 30)) * 0.032) })
  }
}

extension DirectChecks {
  // Control instrumental. La textura, la cámara y los niveles son constantes.
  // Medimos cuánto cambio aparente puede introducir la ruta del MOV por sí sola.
  static func flat564() throws {
    guard let fixed = CMSampleBufferGetImageBuffer(try scene(0, greenLoss: 0)),
      CVPixelBufferLockBaseAddress(fixed, .readOnly) == kCVReturnSuccess
    else { throw Failure.fixture }
    defer { CVPixelBufferUnlockBaseAddress(fixed, .readOnly) }
    guard let first = CVPixelBufferGetBaseAddress(fixed) else { throw Failure.fixture }
    _ = try roundTrip(
      count: 75,
      inspect: { probe, report in
        let a = probe.source
        let b = probe.replay
        let signal = try DirectSignal564.make(
          a, movie: b, dropped: report.dropped, skipped: report.skipped)
        try check(
          signal.readyCount == 13 && signal.changes.weak == 0
            && signal.frames.allSatisfy { frame in
              frame.zones.allSatisfy { $0.camera == [0, 0, 0] && $0.movie != nil }
            }, "Control sin cambio en cámara")
        var amplitudes = [Double]()
        var j = 0
        for i in a.indices {
          while j < i && abs(a[i].us - a[j + 1].us - 250_000) < abs(a[i].us - a[j].us - 250_000) {
            j += 1
          }
          guard a[j].us >= signal.windowUS, abs(a[i].us - a[j].us - 250_000) <= 25_000,
            abs(b[i].us - b[j].us - 250_000) <= 25_000
          else { continue }
          for z in D.locations.indices {
            guard let start = b[j].values[z], let end = b[i].values[z] else {
              throw Failure.fixture
            }
            amplitudes.append(abs((end.x - end.y) - (start.x - start.y)))
          }
        }
        try check(
          amplitudes.count == signal.changes.windows && amplitudes.count == 481,
          "Mismas ventanas en la prueba y en el control")
        let weak = amplitudes.filter { (0.1..<0.5).contains($0) }.count
        let strong = amplitudes.filter { $0 >= 0.5 }.count
        print(
          "564 · Control estático H.264 1080p · ventanas", amplitudes.count,
          "· débiles aparentes MOV", weak, "· cambios MOV ≥0,5", strong,
          "· p95 absoluto", amplitudes.sorted()[amplitudes.count * 95 / 100],
          "· máximo", amplitudes.max() ?? 0)
        #if os(macOS)
          if let destination = ProcessInfo.processInfo.environment["CAPILAR_564_CONTROL_SINTETICO"]
          {
            try signal.data().write(
              to: URL(fileURLWithPath: destination), options: .withoutOverwriting)
          }
        #endif
      },
      generate: { i in
        let frame = try scene(i, greenLoss: 0)
        guard let image = CMSampleBufferGetImageBuffer(frame),
          CVPixelBufferLockBaseAddress(image, .readOnly) == kCVReturnSuccess
        else { throw Failure.fixture }
        defer { CVPixelBufferUnlockBaseAddress(image, .readOnly) }
        guard let base = CVPixelBufferGetBaseAddress(image) else { throw Failure.fixture }
        for row in 0..<1920 {
          guard
            memcmp(
              first.advanced(by: row * CVPixelBufferGetBytesPerRow(fixed)),
              base.advanced(by: row * CVPixelBufferGetBytesPerRow(image)), 1080 * 4) == 0
          else { throw Failure.mismatch("El control tiene píxeles distintos") }
        }
        return frame
      })
  }
}

#if os(macOS)
  extension DirectChecks {
    // Mismo experimento que los controles lentos de 450. La entrada al
    // lector es exclusivamente la señal observada en las dos vías.
    static func series564() throws {
      guard let folder = ProcessInfo.processInfo.environment["CAPILAR_564_PARES"] else {
        throw Failure.fixture
      }
      let url = URL(fileURLWithPath: folder, isDirectory: true)
      try FileManager.default.createDirectory(at: url, withIntermediateDirectories: true)
      let cases: [(String, Double?)] = [
        ("6", 6), ("75", 7.5), ("85", 8.5), ("89", 7.5), ("nula", nil), ("0", nil),
      ]
      for (name, duration) in cases {
        try autoreleasepool {
          _ = try roundTrip(
            count: 421,
            inspect: { probe, report in
              let signal = try DirectSignal564.make(
                probe.source, movie: probe.replay, dropped: report.dropped, skipped: report.skipped)
              try check(
                signal.path == .paired && signal.frames.count == 421
                  && signal.frames[120].cameraUS == 4_000_000 && signal.readyCount == 13,
                "Cadencia y origen de la serie")
              let data = try signal.data()
              try data.write(
                to: url.appendingPathComponent(name + ".json"), options: .withoutOverwriting)
              print(
                "564 · Par", name, "· cuadros", signal.frames.count, "· débiles",
                signal.changes.weak)
            },
            generate: { i in
              let covered = name != "0" && (60..<120).contains(i)
              var fraction = 1.0
              if let duration, i >= 120 {
                fraction = 1 - pow(10, -Double(i - 120) / (30 * duration))
                if name == "89" { fraction = min(0.89, fraction) }
              }
              return try scene(i, flat: covered, greenLoss: 8 * fraction)
            })
        }
      }
    }
  }
#endif

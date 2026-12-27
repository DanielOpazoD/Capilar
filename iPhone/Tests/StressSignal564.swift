#if os(macOS)
  import AVFoundation
  import Foundation

  /// Condiciones prefijadas de la comparación de transporte BGRA y H.264.
  /// La ley y la verdad sintética quedan en un archivo separado de la señal.
  enum StressSignal564 {
    typealias D = DirectCapture
    typealias Checks = DirectChecks
    struct Trial: Codable {
      let file: String
      let profile: String
      let kind: String
      let releaseUS: Int
      let amplitude: Double
      let phase: Bool
      let wave: Bool
      let duration: Double?
      let t90: Double?
      let cap: Double?
      let control: Bool
      let pending: Bool
    }
    struct Manifest: Codable {
      let schema: String
      let frames, fps, releaseUS: Int
      let cases: [Trial]
    }

    static func plan() -> Manifest {
      let profiles: [(String, Double, Bool, Bool)] = [
        ("a", 2.5, false, false), ("b", 5.0, true, false),
        ("c", 8.0, false, true), ("d", 12.0, true, true),
      ]
      let rows: [(String, String, Double?, Double?)] = [
        ("6", "llega", 6, nil), ("68", "llega", 6.8, nil), ("75", "llega", 7.5, nil),
        ("79", "llega", 7.9, nil),
        ("85", "pendiente", 8.5, nil), ("895", "detenida", 7.5, 0.895), ("nula", "nula", nil, nil),
        ("reflejo", "reflejo", nil, nil),
      ]
      var trials = [Trial]()
      for (key, a, phase, wave) in profiles {
        for (tag, kind, d, cap) in rows {
          let t90 = cap == nil ? d : nil
          trials.append(
            Trial(
              file: key + "-" + tag + ".json", profile: key, kind: kind, releaseUS: 4_000_000,
              amplitude: a, phase: phase, wave: wave, duration: d, t90: t90, cap: cap,
              control: t90 == nil, pending: kind == "pendiente"))
        }
      }
      return Manifest(
        schema: "capilar-reto-564", frames: 421, fps: 30, releaseUS: 4_000_000, cases: trials)
    }

    /// Aditivo en niveles digitales. El patrón repite una permutación de los
    /// 729 residuos por cada área de 27 × 27, conservando cambios subunitarios.
    private struct Delta {
      let low, extra: Int
      init(_ level: Double) {
        let count = Int((level * 729).rounded())
        low = Int(floor(Double(count) / 729))
        extra = count - low * 729
      }
      func at(_ rank: Int) -> Int { low + (rank < extra ? 1 : 0) }
    }

    static func render(_ trial: Trial, _ i: Int) throws -> CMSampleBuffer {
      let t = Double(i - 120) / 30
      let covered = (60..<120).contains(i)
      var mean = 1.0
      if let d = trial.duration, t >= 0 {
        mean = min(trial.cap ?? 1, 1 - pow(10, -t / d))
      }
      let sample = try Checks.scene(i, flat: covered, greenLoss: trial.amplitude * mean)
      guard t >= 0 && (trial.phase || trial.wave || trial.kind == "reflejo") else { return sample }
      guard let image = CMSampleBufferGetImageBuffer(sample),
        CVPixelBufferLockBaseAddress(image, []) == kCVReturnSuccess
      else { throw Checks.Failure.fixture }
      defer { CVPixelBufferUnlockBaseAddress(image, []) }
      guard let p = CVPixelBufferGetBaseAddress(image)?.assumingMemoryBound(to: UInt8.self) else {
        throw Checks.Failure.fixture
      }
      let stride = CVPixelBufferGetBytesPerRow(image)
      var sum = 0.0
      for pos in D.locations {
        let u = Double(pos.x) / 108
        let v = Double(pos.y) / 108
        // La media de u+v en las 13 zonas es cero. Las curvas individuales
        // son monótonas y su media sin luz ni cuantización mantiene la ley.
        let phase = trial.phase ? 0.35 * (u + v) * mean * (1 - mean) : 0
        sum += mean + phase
        let wave = trial.wave ? sin(2 * Double.pi * t / 2.7 + 1.4 * u - 0.8 * v) : 0
        // El reflejo predomina en verde y disminuye sin cambio de tejido.
        // Se aplica con más intensidad en el centro que en la periferia.
        let spot =
          trial.kind == "reflejo"
          ? trial.amplitude * (1 - 0.45 * (u * u + v * v)) * pow(10, -t / 6.8) : 0
        let red = Delta(0.85 * wave + 0.35 * spot)
        let green = Delta(1.20 * wave + spot - trial.amplitude * phase)
        let blue = Delta(0.95 * wave + 0.40 * spot)
        for y in (960 + pos.y - 24)...(960 + pos.y + 24) {
          var px = p.advanced(by: y * stride + 4 * (540 + pos.x - 24))
          for x in (540 + pos.x - 24)...(540 + pos.x + 24) {
            let rank = ((x % 27 + 27 * (y % 27)) * 379) % 729
            px[0] = UInt8(Int(px[0]) + blue.at(rank))
            px[1] = UInt8(Int(px[1]) + green.at(rank))
            px[2] = UInt8(Int(px[2]) + red.at(rank))
            px += 4
          }
        }
      }
      try Checks.check(abs(sum / 13 - mean) < 1e-10, "La fase alteró la verdad global")
      return sample
    }

    static func run() throws {
      guard let path = ProcessInfo.processInfo.environment["CAPILAR_564_RETO"] else {
        throw Checks.Failure.fixture
      }
      let root = URL(fileURLWithPath: path, isDirectory: true)
      let manifest = root.deletingLastPathComponent().appendingPathComponent(
        root.lastPathComponent + "-manifiesto.json")
      try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
      let plan = plan()
      let encoder = JSONEncoder()
      encoder.outputFormatting = [.sortedKeys, .prettyPrinted]
      let bytes = try encoder.encode(plan)
      if FileManager.default.fileExists(atPath: manifest.path) {
        try Checks.check(
          try Data(contentsOf: manifest) == bytes, "Condiciones del reto modificadas")
      } else {
        try bytes.write(to: manifest, options: .withoutOverwriting)
      }
      for test in plan.cases {
        try autoreleasepool {
          let file = root.appendingPathComponent(test.file)
          _ = try Checks.roundTrip(
            count: plan.frames,
            inspect: { probe, report in
              let output = try DirectSignal564.make(
                probe.source, movie: probe.replay,
                dropped: report.dropped, skipped: report.skipped)
              try Checks.check(
                output.frames.count == plan.frames && output.frames[120].cameraUS == test.releaseUS,
                "Marcas de presentación inesperadas")
              try output.data().write(to: file, options: .withoutOverwriting)
              print("564 ·", test.file, output.frames.count, output.readyCount)
              fflush(stdout)
            },
            generate: { i in try render(test, i) })
        }
      }
    }
  }
#endif

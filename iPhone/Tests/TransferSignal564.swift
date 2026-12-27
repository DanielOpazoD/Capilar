#if os(macOS)
  import AVFoundation
  import Foundation

  /// Prueba de transferencia con verdad fisiológica programada independientemente
  /// de la iluminación. Ensayo sintético aditivo y multiplicativo en RGB procesado.
  enum TransferSignal564 {
    typealias D = DirectCapture
    typealias Checks = DirectChecks
    typealias Trial = StressSignal564.Trial
    typealias Manifest = StressSignal564.Manifest
    typealias V = SIMD3<Double>

    private struct Generator {
      var state: UInt64 = 0xf6a1_fcfc_6501_bd46
      mutating func uniform(_ a: Double, _ b: Double) -> Double {
        state &+= 0x9E37_79B9_7F4A_7C15
        var z = state
        z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
        z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
        let u = Double((z ^ (z >> 31)) >> 11) / 9_007_199_254_740_992
        return a + (b - a) * u
      }
    }
    private struct Field {
      let key: String
      let amplitude: Double
      let rgb: V
      let weights, phase: [Double]
      let light, color, period, angle, tintAngle: Double
      let reflection: Int
      let opticalTime: Double
      let cast: V
    }

    private static func fields() -> [Field] {
      var rng = Generator()
      var lights = Array(0..<4)
      for j in (1...3).reversed() { lights.swapAt(j, Int(rng.uniform(0, Double(j + 1)))) }
      var result = [Field]()
      for (index, key) in ["t1", "t2", "t3", "t4"].enumerated() {
        let a = rng.uniform(3.5 + Double(index) * 2, 5.5 + Double(index) * 2)
        let rgb = V(rng.uniform(0.1, 0.54), 1, rng.uniform(0.53, 1.34))
        let cx = rng.uniform(-0.25, 0.25)
        let cy = rng.uniform(-0.25, 0.25)
        let rx = rng.uniform(0.18, 0.77)
        let ry = rng.uniform(0.18, 0.77)
        let angle = rng.uniform(0, Double.pi * 2)
        var weights = [Double]()
        var phase = [Double]()
        for p in D.locations {
          let u = Double(p.x) / 108
          let v = Double(p.y) / 108
          weights.append(
            exp(-rx * (u - cx) * (u - cx) - ry * (v - cy) * (v - cy)) * rng.uniform(0.90, 1.10))
          phase.append((cos(angle) * u + sin(angle) * v) * 0.47 + rng.uniform(-0.13, 0.13))
        }
        let n = Double(weights.count)
        let norm = weights.reduce(0, +) / n
        weights = weights.map { $0 / norm }
        let avg = phase.reduce(0, +) / n
        let covariance = zip(weights, phase).reduce(0.0) { $0 + ($1.0 - 1) * ($1.1 - avg) }
        let variance = weights.reduce(0.0) { $0 + ($1 - 1) * ($1 - 1) }
        phase = zip(weights, phase).map { $0.1 - avg - covariance / variance * ($0.0 - 1) }
        let limit = max(1, (phase.map { abs($0) }.max() ?? 0) / 0.65)
        phase = phase.map { $0 / limit }
        // La forma cambia por zona, con media global tanto ponderada como simple fija.
        precondition(abs(phase.reduce(0, +)) < 1e-8)
        precondition(abs(zip(weights, phase).reduce(0.0) { $0 + $1.0 * $1.1 }) < 1e-8)
        let shape = lights[index]
        let cast: V
        switch shape {
        case 0: cast = rgb
        case 1: cast = rgb + V(0.015, 0, -0.03)
        case 2: cast = V(rng.uniform(0.88, 1.12), 1, rng.uniform(0.8, 1.12))
        default: cast = V(rng.uniform(0.13, 0.38), 1, rng.uniform(1.15, 1.50))
        }
        let time = [6.0, 6.8, 7.5, 7.9][Int(rng.uniform(0, 4))]
        result.append(
          Field(
            key: key, amplitude: a, rgb: rgb, weights: weights, phase: phase,
            light: rng.uniform(0.002, 0.012), color: rng.uniform(0.0006, 0.004),
            period: rng.uniform(2.2, 5.4), angle: angle, tintAngle: rng.uniform(0, Double.pi * 2),
            reflection: shape, opticalTime: time, cast: cast))
      }
      return result
    }

    private static func render(_ f: Field, _ trial: Trial, _ i: Int) throws -> CMSampleBuffer {
      let sample = try Checks.scene(i, flat: (60..<120).contains(i), greenLoss: 0)
      guard i >= 120 else { return sample }
      guard let image = CMSampleBufferGetImageBuffer(sample),
        CVPixelBufferLockBaseAddress(image, []) == kCVReturnSuccess
      else { throw Checks.Failure.fixture }
      defer { CVPixelBufferUnlockBaseAddress(image, []) }
      guard let p = CVPixelBufferGetBaseAddress(image)?.assumingMemoryBound(to: UInt8.self) else {
        throw Checks.Failure.fixture
      }
      let stride = CVPixelBufferGetBytesPerRow(image)
      let t = Double(i - 120) / 30
      let onset = 2 * Double.pi * t / f.period
      let reflect = trial.kind == "reflejo"
      func deficit(_ d: Double, _ k: Int, _ cap: Double? = nil) -> Double {
        let y = min(cap ?? 1, 1 - pow(10, -t / d))
        return (1 - y) * (1 - f.phase[k] * y)
      }
      for (k, pos) in D.locations.enumerated() {
        let u = Double(pos.x) / 108
        let v = Double(pos.y) / 108
        let gray = f.light * sin(onset + f.angle - 0.6 * u + 1.1 * v)
        let tint = f.color * sin(0.65 * onset + f.tintAngle + u + 0.4 * v)
        var optical = V(repeating: gray) + V(tint, 0, -0.65 * tint)
        var additive = V.zero
        let depth = f.amplitude * f.weights[k] / 130
        if let d = trial.duration {
          optical += f.rgb * (depth * deficit(d, k, trial.cap))
        } else if reflect {
          switch f.reflection {
          case 0:
            // Falsación por construcción. Solo la iluminación reproduce el campo
            // de transmisión del tejido de otra toma de esta misma familia.
            optical += f.cast * (depth * deficit(f.opticalTime, k))
          case 1:
            optical += f.cast * (depth * deficit(f.opticalTime * 1.015, k))
          case 2:
            let roll = 1 / (1 + pow(t / (f.opticalTime * 0.55), 3.5))
            additive = f.cast * (f.amplitude * roll * (1 - 0.4 * (u * u + v * v)))
          default:
            let dx = u - 0.43 * sin(t * 0.63 + f.angle)
            let dy = v - 0.35 * cos(t * 0.48 + f.angle)
            let shape = exp(-0.85 * (dx * dx + dy * dy)) * pow(10, -pow(t / f.opticalTime, 1.4))
            additive = f.cast * (f.amplitude * shape)
          }
        }
        let gain = V(exp(optical.x), exp(optical.y), exp(optical.z))
        for y in (960 + pos.y - 24)...(960 + pos.y + 24) {
          var q = p.advanced(by: y * stride + 4 * (540 + pos.x - 24))
          for x in (540 + pos.x - 24)...(540 + pos.x + 24) {
            let rank = ((x % 27 + 27 * (y % 27)) * 379 + 193 * k) % 729
            for c in 0..<3 {
              let a = 2 - c
              let quantile = (Double((rank + c * 137) % 729) + 0.5) / 729
              let value = Double(q[a]) * gain[c] + additive[c]
              q[a] = UInt8(clamping: Int(floor(value + quantile)))
            }
            q += 4
          }
        }
      }
      return sample
    }

    static func run() throws {
      guard let path = ProcessInfo.processInfo.environment["CAPILAR_564_TRANSFER"] else {
        throw Checks.Failure.fixture
      }
      let root = URL(fileURLWithPath: path, isDirectory: true)
      let manifest = root.deletingLastPathComponent().appendingPathComponent(
        root.lastPathComponent + "-manifiesto.json")
      let base = StressSignal564.plan()
      let scenes = fields()
      var trials = [Trial]()
      for f in scenes {
        for test in base.cases.prefix(8) {
          let name = f.key + "-" + test.file.dropFirst(2)
          trials.append(
            Trial(
              file: name, profile: f.key, kind: test.kind, releaseUS: test.releaseUS,
              amplitude: f.amplitude, phase: true, wave: true, duration: test.duration,
              t90: test.t90, cap: test.cap, control: test.control, pending: test.pending))
        }
      }
      let series = Manifest(
        schema: base.schema, frames: base.frames, fps: base.fps, releaseUS: base.releaseUS,
        cases: trials)
      try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
      let encoder = JSONEncoder()
      encoder.outputFormatting = [.sortedKeys, .prettyPrinted]
      try encoder.encode(series).write(to: manifest, options: .withoutOverwriting)
      for (j, trial) in trials.enumerated() {
        let scene = scenes[j / 8]
        try autoreleasepool {
          let file = root.appendingPathComponent(trial.file)
          _ = try Checks.roundTrip(
            count: series.frames,
            inspect: { probe, report in
              let output = try DirectSignal564.make(
                probe.source, movie: probe.replay,
                dropped: report.dropped, skipped: report.skipped)
              try Checks.check(
                output.frames.count == series.frames
                  && output.frames[120].cameraUS == trial.releaseUS,
                "Duración de la prueba de transferencia")
              try output.data().write(to: file, options: .withoutOverwriting)
              print("564 ·", j + 1, "de", trials.count)
              fflush(stdout)
            }, generate: { i in try render(scene, trial, i) })
        }
      }
    }
  }
#endif

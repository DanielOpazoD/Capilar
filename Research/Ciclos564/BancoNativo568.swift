import AVFoundation
import Foundation

/// La cámara es sintética. Se ejerce la ruta Swift, con reposo, oclusión y traslación real de píxeles.
@main struct NativeBench {
  typealias Check = DirectChecks
  typealias V = SIMD3<Double>
  struct Trial: Codable {
    let profile: Int
    let kind: String
    let d: Double?
    let file: String
    let releaseUS: Int
  }
  static func run(_ trial: Trial, _ root: URL) throws {
    let take = DirectSignal564.Take()
    let id = trial.profile
    let angle = Double(id) * 0.89
    let amplitude = 0.026 + 0.006 * Double(id)
    let tint = V(0.16 + 0.034 * Double(id), 1, 0.88 - 0.2 * cos(angle))
    let gamma = 0.8 + 0.12 * Double((id * 3) % 7)
    let phase = 0.8 + 0.41 * Double(id)
    for i in 0...360 {
      try autoreleasepool {
        let dx = i < 120 ? 0 : 4 * (1 + id % 4)
        let dy = i < 120 ? 0 : 4 * (id % 3 - 1)
        let sample = try Check.scene(i, dx: dx, dy: dy, flat: (60..<120).contains(i), greenLoss: 0)
        if i >= 120 {
          guard let image = CMSampleBufferGetImageBuffer(sample),
            CVPixelBufferLockBaseAddress(image, []) == 0
          else { throw Check.Failure.fixture }
          do {
            defer { CVPixelBufferUnlockBaseAddress(image, []) }
            guard let p = CVPixelBufferGetBaseAddress(image)?.assumingMemoryBound(to: UInt8.self)
            else { throw Check.Failure.fixture }
            let stride = CVPixelBufferGetBytesPerRow(image)
            let t = Double(i - 120) / 30
            let points = DirectCapture.locations + DirectCapture.ring568
            for (k, offset) in points.enumerated() {
              let x = 540 + dx + offset.x
              let y = 960 + dy + offset.y
              let u = Double(offset.x) / 162
              let v = Double(offset.y) / 162
              let gradient = u * sin(angle) + v * cos(angle)
              let common = 0.009 * sin(phase * t + angle) * (1 + 0.38 * gradient)
              var light = V(repeating: common)
              light += 0.004 * sin(phase * t + 0.31) * V(0.9, -0.35, 0.08) * (1 - 0.25 * u)
              // En los cuatro últimos perfiles se agrega una mancha de luz móvil no plana.
              if id >= 4 {
                let spot = u - 0.42 * sin(t + angle)
                light += 0.004 * exp(-2.4 * (spot * spot + v * v)) * V(0.28, 1, 0.52)
              }
              if let d = trial.d, k < 13 || trial.kind == "extendida" {
                let full = 1 - pow(10.0, -pow(t / d, gamma))
                let y = trial.kind == "detenida" ? min(0.895, full) : full
                let depth = amplitude * (1 + 0.2 * gradient)
                // Solo cambia la interpretación generativa de "local" y su gemelo de 6,8 s.
                let lag = k < 13 ? 0.32 * gradient : 0
                light += tint * (depth * (1 - y) * (1 - lag * y))
              }
              let mult = V(exp(light.x), exp(light.y), exp(light.z))
              for yy in y - 24...y + 24 {
                var pixel = p.advanced(by: yy * stride + 4 * (x - 24))
                for xx in x - 24...x + 24 {
                  let rank = ((xx % 27 + 27 * (yy % 27)) * 139 + 47 * k + 67 * id) % 729
                  for c in 0..<3 {
                    let quantile = (Double((rank + c * 173) % 729) + 0.5) / 729
                    let value = Double(pixel[2 - c]) * mult[c]
                    pixel[2 - c] = UInt8(clamping: Int(floor(value + quantile)))
                  }
                  pixel += 4
                }
              }
            }
          }
        }
        try Check.check(try take.push(sample, camera: Check.settings()), "Cuadro no capturado")
      }
    }
    let signal = try take.finish()
    try Check.check(
      signal.frames.count == 361 && signal.frames[120].cameraUS == trial.releaseUS, "Retirada")
    try signal.data().write(
      to: root.appendingPathComponent(trial.file), options: .withoutOverwriting)
  }
  static func main() throws {
    let root = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
    let plan: [(String, Double?)] = [
      ("llega", 6), ("llega", 6.8), ("llega", 7.5), ("llega", 7.9), ("pendiente", 8.5),
      ("detenida", 7.5), ("nula", nil), ("extendida", 6.8), ("local", 6.8),
    ]
    var trials: [Trial] = []
    for id in 0..<8 {
      for (j, item) in plan.enumerated() {
        trials.append(
          Trial(
            profile: id, kind: item.0, d: item.1, file: "p\(id)-\(j).json", releaseUS: 4_000_000))
      }
    }
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys, .prettyPrinted]
    try encoder.encode(trials).write(
      to: root.appendingPathComponent("pruebas.json"), options: .withoutOverwriting)
    for trial in trials {
      try run(trial, root)
      print(trial.file)
      fflush(stdout)
    }
  }
}

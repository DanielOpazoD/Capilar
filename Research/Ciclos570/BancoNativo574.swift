import AVFoundation
import Foundation

/// La cámara es sintética. Se ejerce la ruta Swift, con reposo, oclusión y traslación real de píxeles.
@main struct NativeBench {
  typealias Check = DirectChecks
  typealias V = SIMD3<Double>
  struct Trial: Codable {
    let profile: Int
    let kind: String
    let d: Double
    let lamp: Bool
    let file: String
    let releaseUS: Int
  }
  static func run(_ trial: Trial, _ root: URL) throws {
    let take = DirectSignal564.Take(sensors: true)
    let id = trial.profile
    let angle = Double(id) * 0.89
    let amplitude = 0.026 + 0.006 * Double(id)
    let tint = V(0.16 + 0.034 * Double(id), 1, 0.88 - 0.2 * cos(angle))
    let gamma = 0.8 + 0.12 * Double((id * 3) % 7)
    let phase = 0.8 + 0.41 * Double(id)
    let pre = trial.lamp ? 31 : 0
    let f = trial.lamp ? 0.72 : 1.0
    func level(_ t: Double) -> Double {
      return 1 - pow(10.0, -pow(max(t, 0) / trial.d, gamma))
    }
    func spin(_ t: Double) -> Double {
      let ramp = min(1, max(0, (t + 1.8) / 1.6))
      let extra = trial.kind == "giro" ? 0.7 * ramp * (1 - level(t)) : 0
      return 0.11 * sin(2.8 * t + angle) + extra
    }
    for i in -pre...360 {
      try autoreleasepool {
        let dx = i < 120 ? 0 : 4 * (1 + id % 4)
        let dy = i < 120 ? 0 : 4 * (id % 3 - 1)
        let sample = try Check.scene(
          i + pre, dx: dx, dy: dy, flat: (60..<120).contains(i), greenLoss: 0)
        if !(60..<120).contains(i) {
          guard let image = CMSampleBufferGetImageBuffer(sample),
            CVPixelBufferLockBaseAddress(image, []) == 0
          else { throw Check.Failure.fixture }
          do {
            defer { CVPixelBufferUnlockBaseAddress(image, []) }
            guard let p = CVPixelBufferGetBaseAddress(image)?.assumingMemoryBound(to: UInt8.self)
            else { throw Check.Failure.fixture }
            let stride = CVPixelBufferGetBytesPerRow(image)
            // La fuente afecta toda la superficie. Restringirla a ventanas cuadradas inventaría
            // bordes de luz que borran el patrón global de textura del capturador.
            if i < 0 {
              for yy in 710..<1210 {
                var pixel = p.advanced(by: yy * stride + 290 * 4)
                for _ in 290..<790 {
                  for c in 0..<3 { pixel[c] = UInt8((Double(pixel[c]) * f).rounded()) }
                  pixel += 4
                }
              }
            } else {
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
                light *= f

                var add = V.zero
                let kind = trial.kind
                let depth = amplitude * (1 + 0.2 * gradient)
                if k < 13 { light += tint * (f * depth * 0.11 * sin(2.8 * t + angle) / 0.7) }
                if i >= 120 {
                  let full = level(t)
                  let halted = kind == "detenida" || kind == "deriva"
                  let y = halted ? min(0.895, full) : full
                  let base = depth * (1 - y)
                  if kind == "neutra" { light += V(repeating: f * 0.021 * sin(t * 1.4)) }
                  if k < 13 {
                    switch kind {
                    case "nula": break
                    case "forma": light += V(repeating: base)
                    case "aditiva": add = V(167, 133, 67) * tint * (f * base)
                    case "sombra":
                      light += V(0.13, 1, 0.6) * (base * f * (1 + 0.4 * u * cos(t * 0.6)))
                    case "deriva": light += tint * (base - f * depth * 0.01 * min(1, t / 7))
                    case "giro", "copia": light += tint * (base * f)
                    default: light += tint * base
                    }
                  } else if kind == "contaminada" && k < 16 {
                    light += tint * (base * 0.35)
                  }
                }
                let mult = V(exp(light.x), exp(light.y), exp(light.z))
                for yy in y - 24...y + 24 {
                  var pixel = p.advanced(by: yy * stride + 4 * (x - 24))
                  for xx in x - 24...x + 24 {
                    let rank = ((xx % 27 + 27 * (yy % 27)) * 139 + 47 * k + 67 * id) % 729
                    for c in 0..<3 {
                      let quantile = (Double((rank + c * 173) % 729) + 0.5) / 729
                      let value = Double(pixel[2 - c]) * mult[c] + add[c]
                      pixel[2 - c] = UInt8(clamping: Int(floor(value + quantile)))
                    }
                    pixel += 4
                  }
                }
              }
            }
          }
        }
        let time = Double(i - 120) / 30
        let h = 1.0 / 60
        let omega = (spin(time + h) - spin(time - h)) * 30
        let rates = [omega, 0.28 * cos(3.2 * time), 0.0].map { $0 * Double.pi / 180 }
        try Check.check(
          try take.push(
            sample, camera: Check.settings(), spin: .init(rates, offset: 0), meteringEV: 0,
            torch: trial.lamp && i >= 0 ? 0.08 : 0), "Cuadro no capturado")
        if i == -1 { try take.separateLight() }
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
    let durations = [3, 4.8, 6, 6.3, 6.8, 7.1, 7.5, 7.8]
    let cases = [
      "llega", "neutra", "contaminada", "detenida", "deriva", "nula", "aditiva", "sombra", "forma",
      "giro", "pendiente", "copia",
    ]
    let worker = Int(CommandLine.arguments[2])!
    var trials: [Trial] = []
    for (id, d) in durations.enumerated() {
      for lamp in [false, true] {
        for (j, kind) in cases.enumerated() {
          trials.append(
            Trial(
              profile: id, kind: kind, d: kind == "pendiente" ? 8.5 : d, lamp: lamp,
              file: "p\(id)-\(lamp ? 1 : 0)-\(j).json", releaseUS: 4_000_000))
        }
      }
    }
    if worker == 0 {
      let encoder = JSONEncoder()
      encoder.outputFormatting = [.sortedKeys, .prettyPrinted]
      try encoder.encode(trials).write(
        to: root.appendingPathComponent("pruebas.json"), options: .withoutOverwriting)
    }
    for trial in trials where trial.profile % 4 == worker {
      try run(trial, root)
      print(trial.file)
      fflush(stdout)
    }
  }
}

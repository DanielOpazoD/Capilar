import AVFoundation
import Foundation

/// Prueba de transferencia. No importa pesos ni emplea predicciones del lector.
@main struct Banco600 {
  typealias Check = DirectChecks
  typealias V = SIMD3<Double>
  struct Trial: Codable {
    let profile: Int
    let kind: String
    let d: Double
    let lamp, rest: Bool
    let lag: Double
    let file: String
    let releaseUS: Int
  }

  // Permutación reproducible, tanto para ordenar perfiles como para no codificar
  // en el nombre o la posición si una captura corresponde al control de un par.
  static func permute(_ x: UInt64) -> UInt64 {
    var q = x &+ 0x9e37_79b9_7f4a_7c15
    q = (q ^ (q >> 30)) &* 0xbf58_476d_1ce4_e5b9
    q = (q ^ (q >> 27)) &* 0x94d0_49bb_1331_11eb
    return q ^ (q >> 31)
  }

  static func run(_ trial: Trial, _ output: URL) throws {
    let id = trial.profile - 60000
    let kind = trial.kind
    let take = DirectSignal564.Take(sensors: true)
    func draw(_ key: Int) -> Double {
      Double(permute(UInt64(60_000_000 + 128 * id + key)) >> 11) / 9_007_199_254_740_992
    }
    let a = draw(0) * 2 * .pi
    let b = draw(1) * 2 * .pi
    let f = trial.lamp ? 0.63 + 0.21 * draw(2) : 1.0
    let amplitude = 0.026 + 0.051 * draw(3)
    let tint = V(0.095 + 0.305 * draw(4), 1, 0.44 + 0.77 * draw(5))
    let angular = trial.rest ? 0.002 + draw(6) * 0.006 : 0.070 + draw(6) * 0.065
    let gamma = 0.68 + 1.14 * draw(7)
    let mix = 0.25 + 0.4 * draw(8)
    let scale = 0.55 + 0.45 * draw(9)
    let rate = 2.6 + 1.95 * draw(10)
    let ceiling = 0.87 + 0.0299 * draw(11)
    let phase = 0.7 + 2.1 * draw(12)
    let hotspot = draw(13) < 0.48 ? 0.0 : 0.0025 + 0.004 * draw(14)
    let slope = 0.16 + draw(15) * 0.21
    let slide = 1 + Int(draw(16) * 3)
    let offsetX = 4 + 8 * (Int(draw(23) * 10) - 5)
    let offsetY = 4 + 8 * (Int(draw(24) * 8) - 4)
    // La cámara y el tejido comparten una luz continua. Sobre el material
    // se desplaza una reflexión más estrecha que el campo de luz general.
    let roughness = 0.16 + 0.23 * draw(17)
    let glint = 0.12 + 1.5 * draw(18)
    let pulseTime = 0.3 + 4.1 * draw(19)
    let pulseWidth = 0.09 + 0.56 * draw(20)
    let emitter = V(0.82 + draw(21) * 0.29, 1, 0.68 + draw(22) * 0.39)
    let compensation = V(0.75 + 0.5 * draw(25), 0.75 + 0.5 * draw(26), 0.75 + 0.5 * draw(27))
    // Respuesta tonal por canal. La amplitud del movimiento y la resolución del
    // sensor se comparten entre todas las intervenciones sobre el mismo perfil.
    let exposure = 0.84 + draw(28) * 0.20
    let gainRGB = V(0.94 + draw(29) * 0.12, 1, 0.94 + draw(30) * 0.12)
    let tone = 0.85 + draw(31) * 0.30
    let response = V(tone + draw(32) * 0.08 - 0.04, tone, tone + draw(33) * 0.08 - 0.04)
    let pre = trial.lamp ? 31 : 0
    let points = DirectCapture.locations + DirectCapture.ring568

    // Dos contribuciones positivas con velocidades diferentes, normalizadas en z=1.
    // El desfase local es impar en la coordenada material, con media cero sobre 13 zonas.
    func level(_ time: Double) -> Double {
      let z = max(0, time) / trial.d
      let exponent = (1 - mix) * pow(z, gamma) + mix * pow(z, 2.15 - gamma * 0.45)
      return 1 - pow(10.0, -exponent)
    }
    let coordinate = points.map { (Double($0.x) * cos(a) + Double($0.y) * sin(a)) / 108 }
    try Check.check(abs(coordinate.prefix(13).reduce(0, +)) < 1e-12, "Desfase neto")
    try Check.check(abs(level(trial.d) - 0.9) < 1e-12, "Reloj del simulador")
    func tilt(_ t: Double) -> Double {
      let recovery = kind == "giro" ? scale * min(1, max(0, (t + 1.83) / 1.53)) * (1 - level(t)) : 0
      return angular * (sin(rate * t + b) + 0.18 * cos(1.7 * t + a)) + recovery
    }
    func roll(_ t: Double) -> Double {
      angular * (0.84 * sin((rate + 1.12) * t + a) - 0.12 * cos(2.17 * t + b))
    }
    func site(_ k: Int, _ t: Double) -> (V, V) {
      let u = Double(points[k].x) / 162
      let v = Double(points[k].y) / 162
      let axis = coordinate[k]
      let common = (0.008 * sin(t * phase + b) + 0.002 * cos(t * 0.7 + a)) * (1 + slope * axis)
      let spectral = 0.0028 * sin(phase * t * 1.3 + a) * (1 + 0.18 * v - 0.16 * u)
      let distance = u - 0.48 * cos(phase * t + b)
      let spot = hotspot * exp(-2.7 * (distance * distance + (v + 0.18) * (v + 0.18)))
      var light = V(repeating: common)
      light += V(0.77, -0.41, 0.16) * spectral
      light += V(0.32, 1, 0.43) * spot
      light *= f
      let depth = amplitude * (1 + 0.19 * (u * sin(b) + v * cos(b)))
      if k < 13 {
        light += tint * (depth * f * (tilt(t) + 0.19 * roll(t)) / scale)
      }
      // Coord. tangenciales de la normal local de un elipsoide. La
      // posición especular cambia con el ángulo de cámara y la luz ambiente.
      let nx = 0.74 * u + 0.11 * v
      let ny = 0.50 * v - 0.08 * u
      let nz = sqrt(max(0, 1 - nx * nx - ny * ny))
      let hx = 0.38 * sin(phase * 0.65 * t + a) + tilt(t) * .pi / 180
      let hy = 0.18 * cos(phase * t + b) + roll(t) * .pi / 180
      let hz = sqrt(max(0, 1 - hx * hx - hy * hy))
      let reflection = exp((nx * hx + ny * hy + nz * hz - 1) / (roughness * roughness))
      var additive = emitter * (glint * reflection)
      if t >= 0 {
        let full = level(t)
        let halted = kind == "detenida" || kind == "deriva" || kind == "mixta"
        let y = halted ? min(full, ceiling) : full
        let local = y + trial.lag * axis * y * (1 - y)
        if kind == "neutra" {
          let wave: Double = sin(1.08 * t + b) * (1.0 - exp(-t * 1.8))
          light += V(repeating: f * 0.022 * wave)
        }
        if k < 13 {
          switch kind {
          case "nula", "giro":
            break
          case "sombra":
            // Una sombra coloreada se retira lateralmente en sincronía con el operador.
            let shift = sin(0.84 * t + b) * 0.36
            let lobe = exp(-1.65 * ((u - shift) * (u - shift) + (v + 0.1) * (v + 0.1)))
            let spectralMix = tint * 0.84 + V(0.17, 1, 0.66) * 0.16
            let shade: Double = f * depth * (1.0 - y) * (0.62 + 0.52 * lobe)
            light += spectralMix * shade
          case "aditiva":
            additive += V(167, 133, 67) * tint * (depth * f * (1 - local))
          case "rafaga":
            // Un foco cruza la zona mientras decae un reflejo neutro.
            let tau = (t - pulseTime - 0.39 * u) / pulseWidth
            let pulse = exp(-0.5 * tau * tau)
            additive += emitter * (reflection * (5 + 12 * pulse) * (1 - y) + 5 * pulse)
          case "reflejo":
            // Reflexión de una fuente coloreada en piel sin cambio de absorción.
            let source = V(0.32, 1, 0.46)
            let field = 0.61 + 0.39 * reflection
            additive += source * (129 * depth * (1 - local) * field)
          case "mixta":
            let target = full + trial.lag * axis * full * (1 - full)
            let deficit = V(repeating: 1 - local) + compensation * (local - target)
            light += tint * deficit * depth
          case "deriva":
            let delta = f * depth * (0.925 - ceiling) * min(1, t / 7.5)
            light += tint * (depth * (1 - local) - delta)
          case "llega", "contaminada", "neutra", "pendiente", "detenida", "copia":
            // En la copia, la misma modulación física se atribuye a un filtro local
            // sobre un tejido invariable. Ninguna etiqueta se agrega al JSON de señal.
            light += tint * (depth * (1 - local))
          default: preconditionFailure("Caso desconocido")
          }
        } else if kind == "contaminada" && (k + id) % 8 < 3 {
          light += tint * (depth * 0.29 * (1 - y))
        }
      }
      let coded = light * response
      let diffuse = V(exp(coded.x), exp(coded.y), exp(coded.z))
      return (diffuse * gainRGB * exposure, additive * gainRGB * exposure)
    }

    // Variar la textura de partida por perfil. Usamos el desplazamiento de la
    // propia escena, que traslada el patrón, pero no los tiempos ni las etiquetas.
    for i in -pre...420 {
      try autoreleasepool {
        let t = Double(i - 120) / 30
        let dx =
          i < 120 ? 0 : 4 * (slide + (trial.rest ? 0 : Int((0.97 * sin(1.1 * t + a)).rounded())))
        let dy = i < 120 ? 0 : 4 * ((id % 3) - 1)
        let hidden = (60..<120).contains(i)
        let sample = try Check.scene(
          i + pre, dx: dx + offsetX, dy: dy + offsetY, flat: hidden, greenLoss: 0)
        if !hidden {
          guard let image = CMSampleBufferGetImageBuffer(sample),
            CVPixelBufferLockBaseAddress(image, []) == 0
          else { throw Check.Failure.fixture }
          defer { CVPixelBufferUnlockBaseAddress(image, []) }
          guard let p = CVPixelBufferGetBaseAddress(image)?.assumingMemoryBound(to: UInt8.self)
          else { throw Check.Failure.fixture }
          let stride = CVPixelBufferGetBytesPerRow(image)
          if i < 0 {
            for y in 710..<1210 {
              var pixel = p.advanced(by: y * stride + 4 * 290)
              for _ in 290..<790 {
                for c in 0..<3 {
                  pixel[c] = UInt8(
                    clamping: Int((Double(pixel[c]) * f * exposure * gainRGB[2 - c]).rounded()))
                }
                pixel += 4
              }
            }
          } else {
            for (k, point) in points.enumerated() {
              let x = 540 + dx + point.x
              let y = 960 + dy + point.y
              let (gain, add) = site(k, t)
              for yy in y - 23...y + 23 {
                var pixel = p.advanced(by: yy * stride + 4 * (x - 23))
                for xx in x - 23...x + 23 {
                  // Dithering dependiente del material. Igual ruido de cuantización en todos los controles del perfil.
                  let rank =
                    (((xx - dx) % 27 + 27 * ((yy - dy) % 27)) * 173 + 31 * k + 59 * id + 11
                      * (i % 23)) % 729
                  for c in 0..<3 {
                    let quantile = (Double((rank + c * 143) % 729) + 0.5) / 729
                    let value = Double(pixel[2 - c]) * gain[c] + add[c]
                    pixel[2 - c] = UInt8(clamping: Int(floor(value + quantile)))
                  }
                  pixel += 4
                }
              }
            }
          }
        }
        let lag = 0.0041 * sin(6.4 * t + b)
        let stamp = t + lag
        let h = 1.0 / 60
        let angleRates = [
          tilt(stamp + h) - tilt(stamp - h), roll(stamp + h) - roll(stamp - h), 0.0,
        ]
        let rates = angleRates.map { $0 * 30 * Double.pi / 180 }
        let spin = DirectSignal564.Spin570(rates, offset: lag)
        let passed = try take.push(
          sample, camera: Check.settings(), spin: spin, meteringEV: 0,
          torch: trial.lamp && i >= 0 ? 0.08 : 0)
        try Check.check(passed, "Límite de captura")
        if i == -1 { try take.separateLight() }
      }
    }
    let signal = try take.finish()
    try Check.check(
      signal.frames.count == 421 && signal.frames[120].cameraUS == trial.releaseUS, "Tiempos")
    // Preservar en laboratorio incluso los rechazos completos de referencia.
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys]
    let data = try signal.readyCount > 0 ? signal.data() : encoder.encode(signal)
    try data.write(to: output.appendingPathComponent(trial.file), options: .withoutOverwriting)
  }

  static func main() throws {
    let root = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
    let worker = Int(CommandLine.arguments[2])!
    let exam = CommandLine.arguments[3] == "swift"
    let size = exam ? 48 : 16
    let begin = exam ? 100 : 0
    var plan = [Trial]()
    for j in 0..<size {
      let id = begin + j
      let block = j % 4
      let combo = (j / 4 + block) % 4
      func draw(_ key: Int) -> Double {
        Double(permute(UInt64(60_100_000 + id * 8 + key)) >> 11) / 9_007_199_254_740_992
      }
      let lag = draw(0) < 0.20 ? 0.0 : 0.03 + 0.58 * draw(1)
      let lo = [1.05, 3.0, 6.0, 7.5][block]
      let hi = [3.0, 6.0, 7.5, 8.0][block]
      let d = lo + (hi - lo) * (Double(j / 4) + 0.02 + 0.96 * draw(2)) / Double(size / 4)
      var labels = [
        "llega", "neutra", "contaminada", "detenida", "deriva", "sombra", "aditiva",
        "giro", "rafaga", "reflejo", "mixta", "pendiente",
      ]
      if combo == ((block * 3 + j / 16) % 4) { labels.append("copia") }
      for (index, kind) in labels.enumerated() {
        let token = String(permute(UInt64(6_002_000 + id * 16 + index)), radix: 16)
        let time = kind == "pendiente" ? 8.03 + 1.85 * draw(3) : d
        plan.append(
          Trial(
            profile: 60000 + id, kind: kind, d: time, lamp: combo >= 2, rest: combo % 2 == 0,
            lag: lag, file: token + ".json", releaseUS: 4_000_000))
      }
    }
    precondition(plan.count == size * 12 + size / 4)
    plan.sort { $0.file < $1.file }
    if worker == 0 {
      let encoder = JSONEncoder()
      encoder.outputFormatting = [.sortedKeys, .prettyPrinted]
      try encoder.encode(plan).write(
        to: root.appendingPathComponent("pruebas.json"), options: .withoutOverwriting)
    }
    for (j, trial) in plan.enumerated() where j % 6 == worker {
      try run(trial, root)
      print(trial.file)
      fflush(stdout)
    }
  }
}

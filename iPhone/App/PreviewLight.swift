import CoreVideo

/// Guía de encuadre previa. El círculo es fijo y no identifica el tejido.
struct PreviewLight {
  static let diameterFraction = 0.28
  static let cadence = 0.16
  static let maxGap = 0.5
  static let timeout = 1.0

  enum Advice: String {
    case waiting, unavailable, red, glare, dark, flat, changing, quiet

    var warning: Bool {
      switch self {
      case .waiting, .unavailable, .quiet: return false
      default: return true
      }
    }

    var message: String {
      switch self {
      case .waiting: return "Comprobando la luz del círculo…"
      case .unavailable: return "Sin guía de luz. Revisa el enfoque y evita reflejos."
      case .red: return "Rojo cerca del máximo. Reduce la luz directa."
      case .glare: return "Hay brillo intenso. Cambia el ángulo de la luz."
      case .dark: return "Hay poca luz. Añade iluminación difusa."
      case .flat: return "Apenas se ve detalle. Revisa la distancia y el enfoque."
      case .changing: return "El color cambia. Apoya el teléfono y estabiliza la luz."
      case .quiet: return "Sin alertas de luz en el círculo. Revisa el enfoque."
      }
    }
  }

  struct Sample {
    let nearRed, white, dark: Double
    let mean: SIMD3<Double>
    let lowDetail: Bool

    var issue: Advice {
      if white >= 0.03 { return .glare }
      if nearRed >= 0.10 { return .red }
      if dark >= 0.65 { return .dark }
      if lowDetail { return .flat }
      return .quiet
    }

    /// BGRA no planar. No se conserva ningún píxel ni se altera la muestra.
    static func read(_ image: CVPixelBuffer) -> Sample? {
      guard CVPixelBufferGetPixelFormatType(image) == kCVPixelFormatType_32BGRA,
            CVPixelBufferLockBaseAddress(image, .readOnly) == kCVReturnSuccess else { return nil }
      defer { CVPixelBufferUnlockBaseAddress(image, .readOnly) }
      let width = CVPixelBufferGetWidth(image), height = CVPixelBufferGetHeight(image)
      let row = CVPixelBufferGetBytesPerRow(image)
      guard min(width, height) >= 128, row >= width * 4,
            let bytes = CVPixelBufferGetBaseAddress(image)?.assumingMemoryBound(to: UInt8.self) else {
        return nil
      }
      let radius = Double(min(width, height)) * PreviewLight.diameterFraction / 2
      var count = 0, red = 0, white = 0, dark = 0
      var sum = SIMD3<Double>.zero, squares = SIMD3<Double>.zero
      // 32 × 32 puntos, con el mismo centro y radio al rotar el video.
      for j in 0..<32 {
        let dy = Double(j) - 15.5
        let y = Int(0.5 * Double(height) + radius * dy / 16)
        for i in 0..<32 {
          let dx = Double(i) - 15.5
          guard dx * dx + dy * dy <= 256 else { continue }
          let x = Int(0.5 * Double(width) + radius * dx / 16)
          let pixel = bytes + y * row + x * 4
          let r = Double(pixel[2]), g = Double(pixel[1]), b = Double(pixel[0])
          let color = SIMD3(r, g, b)
          sum += color
          squares += color * color
          count += 1
          if r >= 250 { red += 1 }
          if min(r, g, b) >= 245 { white += 1 }
          if 0.2126 * r + 0.7152 * g + 0.0722 * b <= 30 { dark += 1 }
        }
      }
      let n = Double(count)
      let mean = sum / n
      let variance = squares / n - mean * mean
      return Sample(nearRed: Double(red)/n, white: Double(white)/n, dark: Double(dark)/n,
                    mean: mean, lowDetail: variance.max() < 6.25)
    }
  }

  private var samples: [Sample] = []
  private var lastTime: Double?

  /// Corrección experimental, una vez antes de congelar la cámara.
  /// El margen de verde protege contra oscurecer toda la imagen por un reflejo localizado.
  func proposedBias(current: Float, minimum: Float, maximum: Float) -> Float? {
    guard samples.count == 5, current.isFinite, minimum.isFinite, maximum.isFinite,
          minimum <= current, current <= maximum, current >= -0.05,
          samples.last?.issue == .red,
          samples.filter({ $0.issue == .red }).count >= 4,
          samples.allSatisfy({ $0.white < 0.03 && $0.mean.y >= 85 && $0.dark < 0.10 })
    else { return nil }
    for c in 0..<3 {
      let levels = samples.map { $0.mean[c] }
      guard levels.max()! - levels.min()! < 14 else { return nil }
    }
    let severe = samples.filter { $0.nearRed >= 0.35 }.count >= 4
    let target = max(minimum, current - (severe ? 0.50 : 0.33))
    return target < current - 0.05 ? target : nil
  }

  /// Conservar solo los últimos cinco resúmenes. Un destello aislado no
  /// dispara el aviso de brillo ni basta para declarar variación temporal.
  mutating func observe(at time: Double, sample: () -> Sample?) -> Advice? {
    guard time.isFinite else { return nil }
    if let lastTime {
      let delta = time - lastTime
      if delta < 0 || delta > Self.maxGap { samples.removeAll() }
      else if delta < Self.cadence { return nil }
    }
    lastTime = time
    guard let next = sample() else {
      samples.removeAll()
      return .unavailable
    }
    samples.append(next)
    guard samples.count >= 5 else { return .waiting }
    if samples.count > 5 { samples.removeFirst() }
    for problem in [Advice.glare, .red, .dark, .flat] {
      if samples.filter({ $0.issue == problem }).count >= 3 { return problem }
    }
    for c in 0..<3 {
      let channel = samples.map { $0.mean[c] }.sorted()
      if channel[3] - channel[1] >= 14 { return .changing }
    }
    return .quiet
  }
}

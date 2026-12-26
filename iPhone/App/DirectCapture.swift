import AVFoundation
import Foundation

/// Comparación instrumental. La trayectoria se calcula únicamente en cámara
/// y se reutiliza en el MOV, sin corregir retrospectivamente con el códec.
/// La cola de captura escribe hasta sealSource y el lector continúa en serie.
final class DirectCapture: CaptureLab.Probe, @unchecked Sendable {
  typealias RGB = CaptureLab.RGB
  typealias Shift = SIMD2<Int>
  // Los índices de zona se guardan por filas, con el centro en el índice 6.
  static let locations: [Shift] = {
    var points = [Shift]()
    for y in -2...2 {
      for x in -2...2 where x * x + y * y <= 4 {
        points.append(Shift(54 * x, 54 * y))
      }
    }
    return points
  }()
  // Muestreo periférico opcional de Directa 568. Radio de 162 px, desde
  // arriba en sentido horario. Los ejes diagonales se redondean al píxel.
  static let ring568: [Shift] = [
    Shift(0, -162), Shift(115, -115), Shift(162, 0), Shift(115, 115),
    Shift(0, 162), Shift(-115, 115), Shift(-162, 0), Shift(-115, -115),
  ]
  private let withRing: Bool
  private var ringTemplates = [LocalPatch?]()
  private(set) var ringSource = [Observation]()
  private let measureTexture: Bool
  private(set) var texture570 = [[Double?]]()
  private var keepTemplate = false
  init(withRing: Bool = false, measureTexture: Bool = false) {
    self.withRing = withRing
    self.measureTexture = measureTexture
  }

  // Conservar la identidad y los bloqueos al pasar de ambiente a luz continua.
  func startLitPhase() throws {
    guard !sealed, withRing, measureTexture, !keepTemplate, template != nil,
          source.count >= 24, source.count == ringSource.count else { throw CaptureLab.Failure.incomplete }
    keepTemplate = true
    source.removeAll()
    ringSource.removeAll()
    texture570.removeAll()
  }

  struct Camera: Sendable {
    let seconds, iso, red, green, blue, lens: Double
    let locked: Bool

    var valid: Bool {
      locked && [seconds, iso, red, green, blue].allSatisfy { $0 > 0 && $0.isFinite }
        && lens.isFinite && (0...1).contains(lens)
    }

    func changes(from base: Camera) -> Quality {
      guard valid, base.valid else { return Quality(unconfirmed: true) }
      let exposure = [seconds / base.seconds, iso / base.iso]
      let gains = [red / base.red, green / base.green, blue / base.blue]
      return Quality(
        exposure: exposure.contains { !(0.98...1.02).contains($0) },
        balance: gains.contains { !(0.98...1.02).contains($0) },
        focus: abs(lens - base.lens) > 0.01)
    }
  }

  struct Quality {
    var unconfirmed = false, exposure = false, balance = false, focus = false
    var stable: Bool { !unconfirmed && !exposure && !balance && !focus }
  }

  /// Las propiedades del dispositivo se leen al recibir el búfer. No son
  /// metadatos de sensor y no se conservan en el resumen.
  var camera: Camera?
  private var reference: Camera?
  private var template: Texture?
  private var localTemplates = [LocalPatch?]()
  private(set) var source = [Observation]()
  private(set) var replay = [Observation]()
  private var sealed = false

  struct Observation {
    let us: Int64
    let shift: Shift?
    let quality: Quality
    var stable: Bool { quality.stable }
    let values: [RGB?]
    let local: [Match]
  }

  enum Match: Equatable {
    case found(Shift)
    case weakTexture, ambiguous, mismatch, edge
  }

  /// Una referencia por zona, siempre en el primer cuadro directo. El
  /// desplazamiento local se calcula relativo a la traslación común.
  private struct LocalPatch {
    static let radius = 6
    static let side = 29
    static let offsets = (-4...4).flatMap { y in
      (-4...4).map { x in (14 + 2 * y) * side + 14 + 2 * x }
    }
    let normalized: [Double]

    // Verde medio en celdas de 2 × 2. La región más alejada sigue a
    // más de 280 píxeles del borde incluso en el anillo externo.
    static func grid(_ p: UnsafePointer<UInt8>, _ stride: Int, _ center: Shift) -> [Double] {
      var values = [Double](repeating: 0, count: side * side)
      let origin = p.advanced(by: (960 + center.y - 29) * stride + 4 * (540 + center.x - 29) + 1)
      for j in 0..<side {
        let row = origin.advanced(by: 2 * j * stride)
        for i in 0..<side {
          let q = row.advanced(by: i * 8)
          values[j * side + i] =
            Double(Int(q[0]) + Int(q[4]) + Int(q[stride]) + Int(q[stride + 4])) / 4
        }
      }
      return values
    }

    init?(_ grid: [Double]) {
      let values = Self.offsets.map { grid[$0] }
      let mean = values.reduce(0, +) / Double(values.count)
      let centered = values.map { $0 - mean }
      let energy = centered.reduce(0) { $0 + $1 * $1 }
      guard energy >= 4 * Double(values.count) else { return nil }
      normalized = centered.map { $0 / sqrt(energy) }
    }

    /// Un pliegue muy contrastado en un extremo puede ocultar una
    /// oclusión en el resto. Comprueba los cuatro cuadrantes del máximo.
    private func agrees(_ grid: [Double], _ offset: Int) -> Bool {
      var confirmed = 0
      for start in [0, 4, 36, 40] {
        var x = 0.0
        var y = 0.0
        var xx = 0.0
        var yy = 0.0
        var xy = 0.0
        for r in 0..<5 {
          for c in 0..<5 {
            let k = start + r * 9 + c
            let a = normalized[k]
            let b = grid[Self.offsets[k] + offset]
            x += a
            y += b
            xx += a * a
            yy += b * b
            xy += a * b
          }
        }
        let a = xx - x * x / 25
        let b = yy - y * y / 25
        guard a >= 0.02 else { continue }
        guard b >= 25 && xy - x * y / 25 >= 0.45 * sqrt(a * b) else { return false }
        confirmed += 1
      }
      return confirmed >= 3
    }

    func match(_ grid: [Double]) -> Match {
      var candidates = [(Shift, Double)]()
      let radius = Self.radius
      let indices = Self.offsets
      var textured = false
      for y in -radius...radius {
        for x in -radius...radius {
          let offset = y * Self.side + x
          var sum = 0.0
          var sq = 0.0
          var product = 0.0
          for k in indices.indices {
            let z = grid[indices[k] + offset]
            sum += z
            sq += z * z
            product += z * normalized[k]
          }
          let energy = sq - sum * sum / Double(indices.count)
          guard energy >= 4 * Double(indices.count) else { continue }
          textured = true
          let score = product / sqrt(energy)
          if score >= 0.63 { candidates.append((Shift(x, y), score)) }
        }
      }
      guard textured else { return .weakTexture }
      guard let best = candidates.max(by: { $0.1 < $1.1 }), best.1 >= 0.70 else { return .mismatch }
      for (position, score) in candidates {
        let d = position &- best.0
        if d.x * d.x + d.y * d.y >= 9 && best.1 - score < 0.07 { return .ambiguous }
      }
      guard abs(best.0.x) < radius, abs(best.0.y) < radius else { return .edge }
      guard agrees(grid, best.0.y * Self.side + best.0.x) else { return .mismatch }
      return .found(best.0 &* 2)
    }
  }

  /// Cinco grupos de textura verde. La normalización por grupo evita que
  /// una diferencia de nivel constante se interprete como desplazamiento.
  private struct Texture {
    static let side = 96
    static let radius = 16
    static let anchors: [Shift] = [
      .zero, Shift(-13, -13), Shift(13, -13), Shift(-13, 13), Shift(13, 13),
    ]
    static let offsets = (-4...4).flatMap { j in (-4...4).map { i in 2 * (j * side + i) } }
    struct Patch {
      let indices: [Int]
      let normalized: [Double]
    }
    let patches: [Patch]

    // Rejilla de 4 × 4 píxeles por celda. En memoria solo durante la toma.
    static func grid(_ p: UnsafePointer<UInt8>, _ stride: Int) -> [Double] {
      var grid = [Double](repeating: 0, count: side * side)
      for j in 0..<side {
        for i in 0..<side {
          let l = 540 + 4 * (i - side / 2)
          let t = 960 + 4 * (j - side / 2)
          var sum = 0
          for k in 0..<4 {
            let z = p.advanced(by: (t + k) * stride + 4 * l + 1)
            sum += Int(z[0]) + Int(z[4]) + Int(z[8]) + Int(z[12])
          }
          grid[j * side + i] = Double(sum) / 16
        }
      }
      return grid
    }

    init(_ grid: [Double]) {
      let mid = Self.side / 2 * (Self.side + 1)
      patches = Self.anchors.compactMap { offset -> Patch? in
        let start = mid + offset.y * Self.side + offset.x
        let indices = Self.offsets.map { start + $0 }
        let values = indices.map { grid[$0] }
        let mean = values.reduce(0, +) / Double(indices.count)
        let d = values.map { $0 - mean }
        let energy = d.reduce(0) { $0 + $1 * $1 }
        guard energy >= 4 * Double(d.count) else { return nil }
        return Patch(indices: indices, normalized: d.map { $0 / sqrt(energy) })
      }
    }

    func match(_ grid: [Double]) -> Shift? {
      guard patches.count >= 3 else { return nil }
      let side = Self.side
      let radius = Self.radius
      var candidates = [(Shift, Double)]()
      for y in -radius...radius {
        for x in -radius...radius {
          let offset = y * side + x
          var score = 0.0
          var votes = 0
          for patch in patches {
            var sum = 0.0
            var sq = 0.0
            var product = 0.0
            for i in patch.indices.indices {
              let z = grid[patch.indices[i] + offset]
              sum += z
              sq += z * z
              product += z * patch.normalized[i]
            }
            let energy = sq - sum * sum / Double(patch.indices.count)
            guard energy >= 4 * Double(patch.indices.count) else { continue }
            let corr = product / sqrt(energy)
            if corr >= 0.65 { votes += 1 }
            score += max(0, corr)
          }
          if votes >= 3 { candidates.append((Shift(x, y), score / Double(patches.count))) }
        }
      }
      guard let best = candidates.max(by: { $0.1 < $1.1 }), best.1 >= 0.65,
        abs(best.0.x) < radius, abs(best.0.y) < radius
      else { return nil }
      for (offset, score) in candidates {
        let d = offset &- best.0
        if d.x * d.x + d.y * d.y >= 36 && best.1 - score < 0.04 { return nil }
      }
      return best.0 &* 4
    }
  }

  private static func sample(_ p: UnsafePointer<UInt8>, _ stride: Int, _ center: Shift) -> RGB? {
    var red = 0
    var green = 0
    var blue = 0
    var clipped = 0
    for y in -13...13 {
      var q = p.advanced(by: (960 + center.y + y) * stride + 4 * (540 + center.x - 13))
      for _ in 0..<27 {
        blue += Int(q[0])
        green += Int(q[1])
        red += Int(q[2])
        if q[1] <= 1 || q[1] >= 254 || q[2] <= 1 || q[2] >= 254 { clipped += 1 }
        q += 4
      }
    }
    return clipped * 20 < 729 ? RGB(Double(red), Double(green), Double(blue)) / 729 : nil
  }

  // Variación del verde dentro de la misma celda de 27 por 27. La media
  // sola no distingue un sumando uniforme de una multiplicación local.
  private static func variation(_ p: UnsafePointer<UInt8>, _ stride: Int, _ center: Shift) -> Double? {
    var sum = 0, squares = 0
    for y in -13...13 {
      var q = p.advanced(by: (960 + center.y + y) * stride + 4 * (540 + center.x - 13))
      for _ in 0..<27 {
        let v = Int(q[1])
        sum += v
        squares += v * v
        q += 4
      }
    }
    let mean = Double(sum)/729
    let sd = sqrt(max(0, Double(squares)/729 - mean*mean))
    return mean > 1 && sd >= 1 ? 22*log(sd/mean) : nil
  }

  func record(_ image: CVPixelBuffer, at time: Double, decoded: Bool) throws {
    guard decoded == sealed, time.isFinite, time >= 0, time < 40.005 else {
      throw CaptureLab.Failure.timing
    }
    let us = Int64((time * 1_000_000).rounded())
    if decoded {
      guard us > (replay.last?.us ?? -1), source.indices.contains(replay.count),
        abs(us - source[replay.count].us) <= 4_000
      else { throw CaptureLab.Failure.timing }
    } else {
      guard us > (source.last?.us ?? -1), us < 40_000_000, source.count < 1200 else {
        throw CaptureLab.Failure.timing
      }
    }
    guard CVPixelBufferGetPixelFormatType(image) == kCVPixelFormatType_32BGRA,
      CVPixelBufferGetWidth(image) == 1080, CVPixelBufferGetHeight(image) == 1920,
      CVPixelBufferLockBaseAddress(image, .readOnly) == kCVReturnSuccess
    else {
      throw CaptureLab.Failure.dimensions
    }
    defer { CVPixelBufferUnlockBaseAddress(image, .readOnly) }
    let stride = CVPixelBufferGetBytesPerRow(image)
    guard stride >= 4320, let raw = CVPixelBufferGetBaseAddress(image) else {
      throw CaptureLab.Failure.dimensions
    }
    let p = raw.assumingMemoryBound(to: UInt8.self)
    let shift: Shift?
    let quality: Quality
    let local: [Match]
    if decoded {
      let prev = source[replay.count]
      shift = prev.shift
      quality = prev.quality
      local = prev.local
    } else {
      defer { camera = nil }
      if reference == nil, camera?.valid == true { reference = camera }
      if let camera, let reference {
        quality = camera.changes(from: reference)
      } else {
        quality = Quality(unconfirmed: true)
      }
      let grid = Texture.grid(p, stride)
      if source.isEmpty && !keepTemplate {
        template = Texture(grid)
        localTemplates = Self.locations.map { LocalPatch(LocalPatch.grid(p, stride, $0)) }
      }
      shift = template?.match(grid)
      if let shift, quality.stable {
        local = Self.locations.indices.map { k in
          guard let patch = localTemplates[k] else { return .weakTexture }
          return patch.match(LocalPatch.grid(p, stride, Self.locations[k] &+ shift))
        }
      } else {
        local = []
      }
    }
    let values: [RGB?] = local.indices.map { k in
      guard let shift, case .found(let residual) = local[k] else { return nil }
      return Self.sample(p, stride, Self.locations[k] &+ shift &+ residual)
    }
    let frame = Observation(us: us, shift: shift, quality: quality, values: values, local: local)
    if withRing && !decoded {
      if source.isEmpty && !keepTemplate {
        ringTemplates = Self.ring568.map { LocalPatch(LocalPatch.grid(p, stride, $0)) }
      }
      var matches = [Match]()
      var colors = [RGB?]()
      if let shift, quality.stable {
        for (k, offset) in Self.ring568.enumerated() {
          let center = offset &+ shift
          let status = ringTemplates[k]?.match(LocalPatch.grid(p, stride, center)) ?? .weakTexture
          matches.append(status)
          if case .found(let residual) = status {
            colors.append(Self.sample(p, stride, center &+ residual))
          } else {
            colors.append(nil)
          }
        }
      }
      if measureTexture {
        let all = local + matches
        let offsets = Self.locations + Self.ring568
        let samples: [Double?] = offsets.indices.map { k in
          guard let shift, all.indices.contains(k), case .found(let residual) = all[k] else { return nil }
          return Self.variation(p, stride, offsets[k] &+ shift &+ residual)
        }
        texture570.append(samples)
      }
      ringSource.append(
        Observation(us: us, shift: shift, quality: quality, values: colors, local: matches))
    }
    if decoded { replay.append(frame) } else { source.append(frame) }
  }

  func sealSource() throws {
    guard !sealed, source.count >= 2 else { throw CaptureLab.Failure.incomplete }
    sealed = true
    template = nil
    localTemplates = []
    ringTemplates = []
    reference = nil
    camera = nil
  }

  struct Changes: Codable, Sendable {
    var comparable = 0, informative = 0, attenuated = 0, erased = 0, inverted = 0
    private(set) var weak = 0, weakErased = 0, weakInverted = 0
    private(set) var meanAbsoluteError: Double?
    private(set) var meanAbsoluteChromaError: Double?

    mutating func add(_ x: Double, _ y: Double, chromaDelta: Double? = nil) {
      comparable += 1
      let mean = meanAbsoluteError ?? 0
      meanAbsoluteError = mean + (abs(x - y) - mean) / Double(comparable)
      if let chromaDelta {
        let previous = meanAbsoluteChromaError ?? 0
        meanAbsoluteChromaError = previous + (abs(chromaDelta) - previous) / Double(comparable)
      }
      // Los cambios de una fracción de nivel se describen en otro grupo.
      // Su magnitud no demuestra que la señal tenga origen fisiológico.
      if (0.1..<0.5).contains(abs(x)) {
        weak += 1
        if abs(y) <= 0.1 * abs(x) { weakErased += 1 }
        if x * y < 0 { weakInverted += 1 }
      }
      guard abs(x) >= 0.5 else { return }
      informative += 1
      if (x < 0 ? -y : y) <= 0.75 * abs(x) { attenuated += 1 }
      if abs(y) <= 0.1 * abs(x) { erased += 1 }
      if x * y < 0 { inverted += 1 }
    }
  }

  struct LocalQuality: Codable, Sendable {
    var tested = 0, tracked = 0, weakTexture = 0, ambiguous = 0, mismatch = 0, edge = 0
    var corrected = 0
    var meanResidualPixels: Double?, maximumResidualPixels: Double?

    mutating func include(_ match: Match) {
      tested += 1
      switch match {
      case .weakTexture: weakTexture += 1
      case .ambiguous: ambiguous += 1
      case .mismatch: mismatch += 1
      case .edge: edge += 1
      case .found(let residual):
        tracked += 1
        if residual != .zero { corrected += 1 }
        let length = hypot(Double(residual.x), Double(residual.y))
        let mean = meanResidualPixels ?? 0
        meanResidualPixels = mean + (length - mean) / Double(tracked)
        maximumResidualPixels = max(maximumResidualPixels ?? 0, length)
      }
    }
  }

  struct Zone: Codable, Sendable {
    let number: Int
    var valid = 0, clipped = 0
    var redError: Double?, greenError: Double?, blueError: Double?
    var short = Changes(), long = Changes()
    var local: LocalQuality?
    mutating func include(_ u: RGB, _ v: RGB) {
      valid += 1
      let n = Double(valid)
      func update(_ previous: Double?, _ delta: Double) -> Double {
        let mean = previous ?? 0
        return mean + (abs(delta) - mean) / n
      }
      redError = update(redError, u.x - v.x)
      greenError = update(greenError, u.y - v.y)
      blueError = update(blueError, u.z - v.z)
    }
  }

  // Datos opcionales para contrastar el simulador. Sin valores RGB absolutos.
  struct Calibration: Codable, Sendable {
    struct Bin: Codable, Sendable {
      let block, zone, count: Int
      let cameraDelta, movieDelta, meanAbsoluteLoss: [Double]
    }
    let schema: String
    let windowMS, pairs, skipped, dropped, gaps: Int
    let bins: [Bin]
  }

  private struct Window {
    var count = 0
    var camera = RGB.zero, movie = RGB.zero, loss = RGB.zero

    mutating func add(_ a: RGB, _ b: RGB) {
      count += 1
      camera += a
      movie += b
      let d = a - b
      loss += RGB(abs(d.x), abs(d.y), abs(d.z))
    }

    func result(_ key: Int) -> Calibration.Bin? {
      guard count >= 3 else { return nil }
      func mean(_ v: RGB) -> [Double] {
        [v.x, v.y, v.z].map { ($0 * 1_000 / Double(count)).rounded() / 1_000 }
      }
      return Calibration.Bin(
        block: key / locations.count, zone: key % locations.count + 1, count: count,
        cameraDelta: mean(camera), movieDelta: mean(movie), meanAbsoluteLoss: mean(loss))
    }
  }

  struct Summary: Codable, Sendable {
    let schema: String
    let pairs, dropped, skipped, gaps, unstable, lost: Int
    let unconfirmed, exposureChanges, balanceChanges, focusChanges: Int
    let maximumOffsetUS: Int64
    let maximumShiftPixels: Double?
    let zones: [Zone]
    let short, long: Changes
    let trackingVersion: Int?
    // Las series sensibles quedan fuera del archivo 334 por construcción.
    var calibration: Calibration? = nil
    var signal: Signal? = nil
    private enum CodingKeys: String, CodingKey {
      case schema, pairs, dropped, skipped, gaps, unstable, lost
      case unconfirmed, exposureChanges, balanceChanges, focusChanges
      case maximumOffsetUS, maximumShiftPixels, zones, short, long, trackingVersion
    }
    var qualified: Bool {
      short.informative > 0 && long.informative > 0
        && dropped + skipped + gaps + unstable + lost == 0 && zones.allSatisfy { $0.valid == pairs }
    }
  }

  // Puntos porcentuales. Un píxel oscuro aislado no anula el denominador
  // porque se usa el color medio de una región sin recorte.
  private static func chroma(_ x: RGB) -> Double {
    100 * (x.x - x.y) / (x.x + x.y)
  }

  func finish(_ report: CaptureLab.Report) throws -> Summary {
    guard sealed, source.count == report.matched else { throw CaptureLab.Failure.incomplete }
    return try Self.summarize(source, replay, dropped: report.dropped, skipped: report.skipped)
  }

  // Duraciones por marcas de presentación. No unir intervalos a través de un
  // salto, una zona saturada, una pérdida de textura o una cámara inestable.
  static func summarize(_ a: [Observation], _ b: [Observation], dropped: Int, skipped: Int) throws
    -> Summary
  {
    guard a.count == b.count, (2...1200).contains(a.count),
      dropped >= 0, skipped >= 0
    else { throw CaptureLab.Failure.incomplete }
    var zones = locations.indices.map { Zone(number: $0 + 1, local: LocalQuality()) }
    var short = Changes()
    var long = Changes()
    var validFrom = Array(repeating: 0, count: zones.count)
    var gaps = 0
    var unstable = 0
    var lost = 0
    var excursion: Double?
    var worst: Int64 = 0
    var starts = [0, 0]
    let durations: [Int64] = [250_000, 1_000_000]
    var windows = [Int: Window]()
    for i in a.indices {
      let x = a[i]
      let y = b[i]
      guard (0..<40_000_000).contains(x.us), (0..<40_005_000).contains(y.us),
        abs(x.us - y.us) <= 4_000, x.shift == y.shift, x.stable == y.stable
      else {
        throw CaptureLab.Failure.timing
      }
      worst = max(worst, abs(x.us - y.us))
      var gap = false
      if i > 0 {
        let left = x.us - a[i - 1].us
        let right = y.us - b[i - 1].us
        guard left > 0, right > 0 else { throw CaptureLab.Failure.timing }
        gap = left > 50_000 || right > 50_000
        if gap { gaps += 1 }
      }
      if !x.stable { unstable += 1 }
      if x.shift == nil { lost += 1 }
      if gap { validFrom = Array(repeating: i, count: zones.count) }
      guard let offset = x.shift, x.stable else {
        validFrom = Array(repeating: i + 1, count: zones.count)
        continue
      }
      guard x.values.count == zones.count, y.values.count == zones.count,
        x.local.count == zones.count, x.local == y.local
      else {
        throw CaptureLab.Failure.dimensions
      }
      excursion = max(excursion ?? 0, hypot(Double(offset.x), Double(offset.y)))
      var indices = [Int?](repeating: nil, count: 2)
      for k in durations.indices {
        let duration = durations[k]
        while starts[k] < i
          && abs(x.us - a[starts[k] + 1].us - duration) < abs(x.us - a[starts[k]].us - duration)
        {
          starts[k] += 1
        }
        let j = starts[k]
        if abs(x.us - a[j].us - duration) <= 25_000 && abs(y.us - b[j].us - duration) <= 25_000 {
          indices[k] = j
        }
      }
      for z in zones.indices {
        zones[z].local?.include(x.local[z])
        guard case .found = x.local[z] else {
          validFrom[z] = i + 1
          continue
        }
        guard let u = x.values[z], let v = y.values[z] else {
          zones[z].clipped += 1
          validFrom[z] = i + 1
          continue
        }
        guard min(u.min(), v.min()) >= 0, max(u.max(), v.max()) <= 255,
          u.sum().isFinite, v.sum().isFinite, u.x + u.y > 0, v.x + v.y > 0
        else { throw CaptureLab.Failure.dimensions }
        zones[z].include(u, v)
        for k in indices.indices {
          guard let j = indices[k], j >= validFrom[z],
            let from = a[j].values[z], let to = b[j].values[z]
          else { continue }
          let incoming = (u.x - u.y) - (from.x - from.y)
          let outgoing = (v.x - v.y) - (to.x - to.y)
          let delta = (chroma(u) - chroma(from)) - (chroma(v) - chroma(to))
          if k == 0 {
            zones[z].short.add(incoming, outgoing, chromaDelta: delta)
            short.add(incoming, outgoing, chromaDelta: delta)
            let block = Int((x.us - a[0].us) / durations[0])
            windows[block * zones.count + z, default: Window()].add(u - from, v - to)
          } else {
            zones[z].long.add(incoming, outgoing, chromaDelta: delta)
            long.add(incoming, outgoing, chromaDelta: delta)
          }
        }
      }
    }
    let bins = windows.keys.sorted().compactMap { windows[$0]?.result($0) }
    let calibration = Calibration(
      schema: "capilar-calibration-340", windowMS: 250, pairs: a.count,
      skipped: skipped, dropped: dropped, gaps: gaps, bins: bins)
    return Summary(
      schema: "capilar-direct-328", pairs: a.count, dropped: dropped, skipped: skipped,
      gaps: gaps, unstable: unstable, lost: lost,
      unconfirmed: a.filter { $0.quality.unconfirmed }.count,
      exposureChanges: a.filter { $0.quality.exposure }.count,
      balanceChanges: a.filter { $0.quality.balance }.count,
      focusChanges: a.filter { $0.quality.focus }.count,
      maximumOffsetUS: worst,
      maximumShiftPixels: excursion, zones: zones, short: short, long: long,
      trackingVersion: 334, calibration: bins.isEmpty ? nil : calibration,
      signal: try Signal.make(a, b, dropped: dropped, skipped: skipped, gaps: gaps, worst: worst))
  }
}

extension DirectCapture {
  /// Comparación por cuadro. Se construye después de verificar ambas cronologías
  /// para no añadir trabajo a la cola de cámara. Nunca codifica las referencias RGB.
  struct Signal: Codable, Sendable {
    enum Status: String, Codable, Sendable {
      case paired, movieClipped, cameraClipped, bothClipped
      case weakTexture, ambiguous, mismatch, edge, unstable, lost
    }
    struct Sample: Codable, Sendable {
      let status: Status
      var camera: [Int]? = nil
      var movie: [Int]? = nil
    }
    struct Frame: Codable, Sendable {
      let cameraUS, movieUS: Int64
      let gap: Bool
      let issues: [String]
      let zones: [Sample]
    }
    let schema: String
    let pixelsPerZone, pairs, dropped, skipped, gaps: Int
    let maximumOffsetUS: Int64
    let originUSByZone: [Int64?]
    let frames: [Frame]

    // El origen es el primer cuadro directo utilizable de cada zona. Mantenerlo
    // fijo conserva el sesgo del MOV y los cambios lentos. No certifica reposo.
    fileprivate static func make(
      _ a: [Observation], _ b: [Observation], dropped: Int, skipped: Int, gaps: Int, worst: Int64
    ) throws -> Signal? {
      let pixels = 27 * 27
      var origins = [Int64?](repeating: nil, count: locations.count)
      var base = [RGB](repeating: .zero, count: locations.count)
      var frames = [Frame]()
      frames.reserveCapacity(a.count)
      for i in a.indices {
        let x = a[i], y = b[i]
        var issues = [String]()
        if x.quality.unconfirmed { issues.append("unconfirmed") }
        if x.quality.exposure { issues.append("exposure") }
        if x.quality.balance { issues.append("balance") }
        if x.quality.focus { issues.append("focus") }
        if x.shift == nil { issues.append("lost") }
        let zones = try locations.indices.map { k -> Sample in
          guard x.stable else { return Sample(status: .unstable) }
          guard x.shift != nil else { return Sample(status: .lost) }
          switch x.local[k] {
          case .weakTexture: return Sample(status: .weakTexture)
          case .ambiguous: return Sample(status: .ambiguous)
          case .mismatch: return Sample(status: .mismatch)
          case .edge: return Sample(status: .edge)
          case .found: break
          }
          guard let u = x.values[k] else {
            return Sample(status: y.values[k] == nil ? .bothClipped : .cameraClipped)
          }
          // El MOV puede estar recortado aunque la cámara aún sea válida.
          guard u.sum().isFinite, u.min() >= 0, u.max() <= 255, u.x + u.y > 0 else {
            throw CaptureLab.Failure.dimensions
          }
          if origins[k] == nil {
            origins[k] = x.us
            base[k] = u
          }
          func relative(_ rgb: RGB) -> [Int] {
            let delta = (rgb - base[k]) * Double(pixels)
            return [delta.x, delta.y, delta.z].map { Int($0.rounded()) }
          }
          let movie = y.values[k].map(relative)
          return Sample(status: movie == nil ? .movieClipped : .paired,
                        camera: relative(u), movie: movie)
        }
        let gap = i > 0 && (x.us - a[i - 1].us > 50_000 || y.us - b[i - 1].us > 50_000)
        frames.append(Frame(cameraUS: x.us, movieUS: y.us, gap: gap, issues: issues, zones: zones))
      }
      guard origins.contains(where: { $0 != nil }) else { return nil }
      return Signal(schema: "capilar-signal-450", pixelsPerZone: pixels, pairs: a.count,
                    dropped: dropped, skipped: skipped, gaps: gaps, maximumOffsetUS: worst,
                    originUSByZone: origins, frames: frames)
    }
  }

  enum Export: Sendable {
    case summary, calibration, signal
    var filename: String {
      switch self {
      case .summary: "Resumen-Capilar-334"
      case .calibration: "Calibracion-Capilar-340"
      case .signal: "Serie-Capilar-450"
      }
    }
  }
}

extension DirectCapture.Summary {
  func data(for format: DirectCapture.Export) throws -> Data {
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys]
    switch format {
    case .summary:
      encoder.outputFormatting.insert(.prettyPrinted)
      return try encoder.encode(self)
    case .calibration:
      guard let calibration else { throw CocoaError(.fileWriteUnknown) }
      return try encoder.encode(calibration)
    case .signal:
      guard let signal else { throw CocoaError(.fileWriteUnknown) }
      return try encoder.encode(signal)
    }
  }
}

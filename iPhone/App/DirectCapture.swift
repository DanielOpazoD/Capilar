import AVFoundation
import Foundation

/// Comparación instrumental. La trayectoria se calcula únicamente en cámara
/// y se reutiliza en el MOV, sin corregir retrospectivamente con el códec.
/// La cola de captura escribe hasta sealSource y el lector continúa en serie.
final class DirectCapture: CaptureLab.Probe, @unchecked Sendable {
  typealias RGB = CaptureLab.RGB
  typealias Shift = SIMD2<Int>
  static let locations = (-2...2).flatMap { y in
    (-2...2).compactMap { x in x * x + y * y <= 4 ? Shift(54 * x, 54 * y) : nil }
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
  private var source = [Observation]()
  private var replay = [Observation]()
  private var sealed = false

  struct Observation {
    let us: Int64
    let shift: Shift?
    let quality: Quality
    var stable: Bool { quality.stable }
    let values: [RGB?]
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
    if decoded {
      let prev = source[replay.count]
      shift = prev.shift
      quality = prev.quality
    } else {
      defer { camera = nil }
      if reference == nil, camera?.valid == true { reference = camera }
      if let camera, let reference {
        quality = camera.changes(from: reference)
      } else {
        quality = Quality(unconfirmed: true)
      }
      let grid = Texture.grid(p, stride)
      if source.isEmpty { template = Texture(grid) }
      shift = template?.match(grid)
    }
    let values = shift.map { d in Self.locations.map { Self.sample(p, stride, $0 &+ d) } } ?? []
    let frame = Observation(us: us, shift: shift, quality: quality, values: values)
    if decoded { replay.append(frame) } else { source.append(frame) }
  }

  func sealSource() throws {
    guard !sealed, source.count >= 2 else { throw CaptureLab.Failure.incomplete }
    sealed = true
    template = nil
    reference = nil
    camera = nil
  }

  struct Changes: Codable, Sendable {
    var comparable = 0, informative = 0, attenuated = 0, erased = 0, inverted = 0
    private(set) var weak = 0, weakErased = 0, weakInverted = 0
    private(set) var meanAbsoluteError: Double?

    mutating func add(_ x: Double, _ y: Double) {
      comparable += 1
      let mean = meanAbsoluteError ?? 0
      meanAbsoluteError = mean + (abs(x - y) - mean) / Double(comparable)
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

  struct Zone: Codable, Sendable {
    let number: Int
    var valid = 0, clipped = 0
    var redError: Double?, greenError: Double?, blueError: Double?
    var short = Changes(), long = Changes()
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

  struct Summary: Codable, Sendable {
    let schema: String
    let pairs, dropped, skipped, gaps, unstable, lost: Int
    let unconfirmed, exposureChanges, balanceChanges, focusChanges: Int
    let maximumOffsetUS: Int64
    let maximumShiftPixels: Double?
    let zones: [Zone]
    let short, long: Changes
    var qualified: Bool {
      short.informative > 0 && long.informative > 0
        && dropped + skipped + gaps + unstable + lost == 0 && zones.allSatisfy { $0.clipped == 0 }
    }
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
    var zones = locations.indices.map { Zone(number: $0 + 1) }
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
      guard x.values.count == zones.count, y.values.count == zones.count else {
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
        guard let u = x.values[z], let v = y.values[z] else {
          zones[z].clipped += 1
          validFrom[z] = i + 1
          continue
        }
        guard min(u.min(), v.min()) >= 0, max(u.max(), v.max()) <= 255,
          u.sum().isFinite, v.sum().isFinite
        else { throw CaptureLab.Failure.dimensions }
        zones[z].include(u, v)
        for k in indices.indices {
          guard let j = indices[k], j >= validFrom[z],
            let from = a[j].values[z], let to = b[j].values[z]
          else { continue }
          let incoming = (u.x - u.y) - (from.x - from.y)
          let outgoing = (v.x - v.y) - (to.x - to.y)
          if k == 0 {
            zones[z].short.add(incoming, outgoing)
            short.add(incoming, outgoing)
          } else {
            zones[z].long.add(incoming, outgoing)
            long.add(incoming, outgoing)
          }
        }
      }
    }
    return Summary(
      schema: "capilar-direct-328", pairs: a.count, dropped: dropped, skipped: skipped,
      gaps: gaps, unstable: unstable, lost: lost,
      unconfirmed: a.filter { $0.quality.unconfirmed }.count,
      exposureChanges: a.filter { $0.quality.exposure }.count,
      balanceChanges: a.filter { $0.quality.balance }.count,
      focusChanges: a.filter { $0.quality.focus }.count,
      maximumOffsetUS: worst,
      maximumShiftPixels: excursion, zones: zones, short: short, long: long)
  }
}

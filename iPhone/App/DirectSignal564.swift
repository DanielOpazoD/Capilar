import AVFoundation
import Foundation

/// Protocolo de investigación. La señal se mide en las celdas rastreadas por
/// DirectCapture. No persiste fotogramas ni intenta inferir un T90.
struct DirectSignal564: Codable, Sendable {
  typealias Observation = DirectCapture.Observation
  typealias RGB = DirectCapture.RGB
  private static let window: Int64 = 1_000_000

  enum Path: String, Codable, Sendable { case camera, paired }
  enum State: String, Codable, Sendable { case ready, missing, unstable }
  enum Status: String, Codable, Sendable {
    case direct, paired, movieClipped, cameraClipped, noReference
    case weakTexture, ambiguous, mismatch, edge, unstable, lost
  }

  struct Reference: Codable, Sendable {
    let state: State
    let count: Int
    let mad, drift: Double?
  }

  struct Zone: Codable, Sendable {
    let status: Status
    var camera: [Double]? = nil
    var movie: [Double]? = nil
  }

  struct Frame: Codable, Sendable {
    let cameraUS: Int64
    let movieUS: Int64?
    let gap: Bool
    let issues: [String]
    let zones: [Zone]
    let ring: [Zone]?
  }

  /// Ventanas de 250 ms que empiezan después del primer segundo. El origen
  /// de las amplitudes es la señal de cámara. El MOV nunca elige las ventanas.
  struct Weak: Codable, Sendable {
    var windows = 0
    var weak = 0
    var paired = 0
    var preserved = 0
    var erased = 0
    var inverted = 0

    mutating func add(_ direct: RGB, _ movie: RGB?) {
      windows += 1
      let a = direct.x - direct.y
      guard (0.1..<0.5).contains(abs(a)) else { return }
      weak += 1
      guard let movie else { return }
      paired += 1
      let ratio = (movie.x - movie.y) / a
      if (0.75...1.25).contains(ratio) { preserved += 1 }
      if abs(ratio) <= 0.1 { erased += 1 }
      if ratio < 0 { inverted += 1 }
    }
  }

  let schema: String
  let path: Path
  let dropped, skipped, gaps: Int
  let windowUS: Int64
  let references: [Reference]
  let ringReferences: [Reference]?
  let frames: [Frame]
  let changes: Weak
  var auxiliary570: Auxiliary570? = nil

  var readyCount: Int { references.filter { $0.state == .ready }.count }

  func data() throws -> Data {
    guard readyCount > 0 else { throw CaptureLab.Failure.incomplete }
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys]
    return try encoder.encode(self)
  }

  // Los vectores publicados son exclusivamente cambios de logaritmos
  // respecto a la mediana de cámara. No se exportan colores absolutos.
  private static func logColor(_ x: RGB?) -> RGB? {
    guard let x, x.sum().isFinite, x.min() > 1, x.max() < 254 else { return nil }
    return 22 * RGB(log(x.x / x.y), log(x.z / x.y), log(x.y))
  }

  private static func median(_ x: [RGB]) -> RGB {
    func middle(_ i: Int) -> Double {
      let a = x.map { $0[i] }.sorted()
      return (a[(a.count - 1) / 2] + a[a.count / 2]) / 2
    }
    return RGB(middle(0), middle(1), middle(2))
  }

  private static func rounded(_ x: Double) -> Double {
    (x * 1_000_000).rounded() / 1_000_000
  }

  private static func anchor(_ direct: [Observation], zone k: Int) -> (Reference, RGB?) {
    var early = [RGB]()
    var late = [RGB]()
    var first = window
    var last = Int64(0)
    for x in direct.prefix(while: { $0.us < window }) {
      guard x.stable, x.shift != nil, case .found = x.local[k],
        let color = logColor(x.values[k])
      else { continue }
      if x.us < window / 2 { early.append(color) } else { late.append(color) }
      first = min(first, x.us)
      last = x.us
    }
    let n = early.count + late.count
    guard n >= 18, min(early.count, late.count) >= 8,
      first <= 200_000, last >= 800_000
    else {
      return (Reference(state: .missing, count: n, mad: nil, drift: nil), nil)
    }
    let both = early + late
    let origin = median(both)
    func magnitude(_ v: RGB) -> RGB { RGB(abs(v.x), abs(v.y), abs(v.z)) }
    let mad = median(both.map { magnitude($0 - origin) })
    let drift = median(late) - median(early)
    // Límites instrumentales preliminares. La estabilidad del primer segundo
    // no garantiza que el operador haya respetado el reposo.
    let stable =
      (mad / RGB(0.20, 0.35, 0.35)).max() <= 1
      && (magnitude(drift) / RGB(0.33, 0.55, 0.55)).max() <= 1
    return (
      Reference(
        state: stable ? .ready : .unstable, count: n,
        mad: rounded(mad.x), drift: rounded(drift.x)),
      stable ? origin : nil
    )
  }

  private static func zone(_ x: Observation, _ y: Observation?, _ k: Int, _ origin: RGB?) -> Zone {
    guard x.stable else { return Zone(status: .unstable) }
    guard x.shift != nil else { return Zone(status: .lost) }
    switch x.local[k] {
    case .weakTexture: return Zone(status: .weakTexture)
    case .ambiguous: return Zone(status: .ambiguous)
    case .mismatch: return Zone(status: .mismatch)
    case .edge: return Zone(status: .edge)
    case .found: break
    }
    guard let u = logColor(x.values[k]) else { return Zone(status: .cameraClipped) }
    guard let origin else { return Zone(status: .noReference) }
    func relative(_ v: RGB) -> [Double] {
      let delta = v - origin
      return [delta.x, delta.y, delta.z].map(rounded)
    }
    let camera = relative(u)
    guard let y else { return Zone(status: .direct, camera: camera) }
    guard let v = logColor(y.values[k]) else { return Zone(status: .movieClipped, camera: camera) }
    return Zone(status: .paired, camera: camera, movie: relative(v))
  }

  static func make(
    _ direct: [Observation], movie: [Observation]? = nil,
    dropped: Int, skipped: Int = 0, interruptions: Set<Int> = [], ring: [Observation]? = nil
  ) throws -> Self {
    guard (2...1200).contains(direct.count), dropped >= 0, skipped >= 0,
      ring == nil || (movie == nil && ring?.count == direct.count),
      movie == nil ? skipped == 0 : movie?.count == direct.count
    else {
      throw CaptureLab.Failure.incomplete
    }
    let n = DirectCapture.locations.count
    for (i, x) in direct.enumerated() {
      guard (0..<40_000_000).contains(x.us), i == 0 || x.us > direct[i - 1].us else {
        throw CaptureLab.Failure.timing
      }
      if x.stable && x.shift != nil {
        guard x.local.count == n && x.values.count == n else { throw CaptureLab.Failure.dimensions }
      }
      if let ring {
        let r = ring[i]
        guard r.us == x.us, r.shift == x.shift, r.stable == x.stable else {
          throw CaptureLab.Failure.timing
        }
        if r.stable && r.shift != nil {
          let expected = DirectCapture.ring568.count
          guard r.local.count == expected && r.values.count == expected else {
            throw CaptureLab.Failure.dimensions
          }
        }
      }
      if let movie {
        let y = movie[i]
        guard (0..<40_005_000).contains(y.us), abs(y.us - x.us) <= 4_000,
          i == 0 || y.us > movie[i - 1].us, x.shift == y.shift, x.local == y.local,
          x.stable == y.stable, x.values.count == y.values.count
        else {
          throw CaptureLab.Failure.timing
        }
      }
    }
    let anchors = (0..<n).map { anchor(direct, zone: $0) }
    let witnesses = ring.map { records in
      DirectCapture.ring568.indices.map { anchor(records, zone: $0) }
    }
    var frames = [Frame]()
    frames.reserveCapacity(direct.count)
    var changes = Weak()
    var gaps = 0
    var j = 0
    var usable = [Int](repeating: 0, count: n)
    var comparable = usable
    for (i, x) in direct.enumerated() {
      let y = movie?[i]
      var issues = [String]()
      if x.quality.unconfirmed { issues.append("unconfirmed") }
      if x.quality.exposure { issues.append("exposure") }
      if x.quality.balance { issues.append("balance") }
      if x.quality.focus { issues.append("focus") }
      if x.shift == nil { issues.append("lost") }
      let zones = (0..<n).map { zone(x, y, $0, anchors[$0].1) }
      let gap = i > 0 && (x.us - direct[i - 1].us > 50_000 || interruptions.contains(i))
      if gap {
        gaps += 1
        usable = [Int](repeating: i, count: n)
        comparable = usable
      }
      if let movie, i > 0, movie[i].us - movie[i - 1].us > 50_000 {
        comparable = [Int](repeating: i, count: n)
      }
      var outer: [Zone]?
      if let ring, let witnesses {
        outer = witnesses.indices.map { zone(ring[i], nil, $0, witnesses[$0].1) }
      }
      frames.append(
        Frame(cameraUS: x.us, movieUS: y?.us, gap: gap, issues: issues, zones: zones, ring: outer))
      while j < i && abs(x.us - direct[j + 1].us - 250_000) < abs(x.us - direct[j].us - 250_000) {
        j += 1
      }
      for k in zones.indices {
        if zones[k].camera == nil { usable[k] = i + 1 }
        if zones[k].movie == nil { comparable[k] = i + 1 }
        guard j >= usable[k], direct[j].us >= window, abs(x.us - direct[j].us - 250_000) <= 25_000,
          let directEnd = x.values[k], let directStart = direct[j].values[k]
        else { continue }
        var delta: RGB?
        if j >= comparable[k], let movie, abs(movie[i].us - movie[j].us - 250_000) <= 25_000,
          let end = movie[i].values[k], let start = movie[j].values[k]
        {
          delta = end - start
        }
        changes.add(directEnd - directStart, delta)
      }
    }
    return Self(
      schema: "capilar-direct-564", path: movie == nil ? .camera : .paired,
      dropped: dropped, skipped: skipped, gaps: gaps, windowUS: window,
      references: anchors.map { $0.0 }, ringReferences: witnesses?.map { $0.0 },
      frames: frames, changes: changes)
  }

  /// Solo se utiliza desde la cola de cámara. El búfer sale de alcance al
  /// terminar push. Ni un escritor de video ni un MOV forman parte de esta vía.
  final class Take {
    private var start: CMTime?
    private var dropped = 0
    private var interruptions = Set<Int>()
    private let probe: DirectCapture
    private let sensing: Bool
    private var records = [Sample570]()
    private var reference: DirectCapture.Camera?
    private var ambient: [Double?]?
    init(withRing: Bool = true, sensors: Bool = false) {
      sensing = sensors && withRing
      probe = DirectCapture(withRing: withRing, measureTexture: sensing)
    }
    var elapsedUS: Int64 { probe.source.last?.us ?? 0 }
    func separateLight() throws {
      guard sensing, ambient == nil, dropped == 0, elapsedUS >= 900000,
        records.allSatisfy({ $0.torch == 0 })
      else { throw CaptureLab.Failure.incomplete }
      let initial = Auxiliary570.green(probe.source, probe.ringSource)
      guard initial[6] != nil, initial.compactMap({ $0 }).count >= 16 else {
        throw CaptureLab.Failure.incomplete
      }
      try probe.startLitPhase()
      ambient = initial
      start = nil
      records.removeAll()
      interruptions.removeAll()
    }
    var count: Int { probe.source.count }

    func noteDrop() {
      dropped += 1
      if count > 0 { interruptions.insert(count) }
    }

    func push(
      _ sample: CMSampleBuffer, camera: DirectCapture.Camera,
      spin: Spin570? = nil, meteringEV: Double? = nil, torch: Double = 0
    ) throws -> Bool {
      let pts = CMSampleBufferGetPresentationTimeStamp(sample)
      guard pts.isNumeric, let image = CMSampleBufferGetImageBuffer(sample) else {
        throw CaptureLab.Failure.timing
      }
      let seconds = CMTimeSubtract(pts, start ?? pts).seconds
      guard seconds.isFinite && seconds >= 0 else { throw CaptureLab.Failure.timing }
      guard seconds < 40, count < 1200 else { return false }
      probe.camera = camera
      try probe.record(image, at: seconds, decoded: false)
      if sensing {
        if reference == nil && camera.valid { reference = camera }
        records.append(Sample570(camera, base: reference, spin: spin, ev: meteringEV, torch: torch))
      }
      if start == nil { start = pts }
      return true
    }

    func finish() throws -> DirectSignal564 {
      try probe.sealSource()
      var result = try DirectSignal564.make(
        probe.source, dropped: dropped, interruptions: interruptions,
        ring: probe.ringSource.isEmpty ? nil : probe.ringSource)
      if sensing {
        result.auxiliary570 = try Auxiliary570(
          signal: result, records: records, probe: probe, ambient: ambient)
      }
      return result
    }
  }
}

extension DirectSignal564 {
  struct Spin570: Codable, Sendable {
    let xyz: [Double]
    let offsetUS: Int
    init?(_ rates: [Double], offset: Double) {
      guard rates.count == 3, rates.allSatisfy({ $0.isFinite && abs($0) <= 40 }),
        offset.isFinite, abs(offset) <= 0.020
      else { return nil }
      xyz = rates.map { ($0 * 1e7).rounded() / 1e7 }
      offsetUS = Int((offset * 1e6).rounded())
    }
  }

  struct Sample570: Codable, Sendable {
    let spin: Spin570?
    let ev, torch: Double?
    let settings: [Double]?
    var texture: [Double?] = []
    init(
      _ c: DirectCapture.Camera, base: DirectCapture.Camera?, spin: Spin570?, ev: Double?,
      torch: Double
    ) {
      self.spin = spin
      self.ev = ev.flatMap { $0.isFinite && abs($0) < 32 ? rounded($0) : nil }
      self.torch = torch.isFinite && (0...1).contains(torch) ? rounded(torch) : nil
      if let b = base, c.valid, b.valid {
        let a = [
          log2(c.seconds / b.seconds), log2(c.iso / b.iso),
          log2(c.red / b.red), log2(c.green / b.green), log2(c.blue / b.blue), c.lens - b.lens,
        ]
        settings = a.allSatisfy({ $0.isFinite }) ? a.map(rounded) : nil
      } else {
        settings = nil
      }
    }
  }

  struct Auxiliary570: Codable, Sendable {
    let samples: [Sample570]
    let ambientRatio: [Double?]?
    static func middle(_ a: [Double]) -> Double? {
      guard a.count >= 18 else { return nil }
      let x = a.sorted()
      return (x[(x.count - 1) / 2] + x[x.count / 2]) / 2
    }
    static func green(_ center: [Observation], _ ring: [Observation]) -> [Double?] {
      (0..<21).map { k in
        let observations = k < 13 ? center : ring
        let j = k < 13 ? k : k - 13
        return middle(
          observations.prefix(while: { $0.us < 1_000_000 }).compactMap { a -> Double? in
            guard a.stable, a.shift != nil, a.local.indices.contains(j), case .found = a.local[j],
              let rgb = a.values[j], rgb.max() < 254, rgb.min() > 1
            else { return nil }
            return rgb.y
          })
      }
    }
    init(signal: DirectSignal564, records: [Sample570], probe: DirectCapture, ambient: [Double?]?)
      throws
    {
      let frames = signal.frames
      let tex = probe.texture570
      guard frames.count == records.count, tex.count == records.count,
        tex.allSatisfy({ $0.count == 21 })
      else { throw CaptureLab.Failure.dimensions }
      func usable(_ i: Int, _ k: Int) -> Double? {
        let zone = k < 13 ? frames[i].zones[k] : frames[i].ring?[k - 13]
        return zone?.camera == nil ? nil : tex[i][k]
      }
      let reference = (0..<21).map { k in
        Self.middle(
          frames.indices.prefix(while: { frames[$0].cameraUS < 1_000_000 }).compactMap {
            usable($0, k)
          })
      }
      samples = records.enumerated().map { i, item in
        var a = item
        a.texture = (0..<21).map { k in
          guard let base = reference[k], let value = usable(i, k) else { return nil }
          return rounded(value - base)
        }
        return a
      }
      if let ambient {
        let lit = Self.green(probe.source, probe.ringSource)
        guard ambient.count == 21, let first = records.first?.torch, first > 0,
          records.allSatisfy({ abs(($0.torch ?? -1) - first) < 0.01 })
        else { throw CaptureLab.Failure.incomplete }
        ambientRatio = (0..<21).map { k in
          guard let a = ambient[k], let b = lit[k], b > 0,
            k < 13
              ? signal.references[k].state == .ready
              : signal.ringReferences?[k - 13].state == .ready
          else { return nil }
          return rounded(a / b)
        }
      } else {
        ambientRatio = nil
      }
    }
  }
}

import Foundation

/// Auditoría 271 sobre los datos inalterados de Señales 256 y una referencia 268.
/// Solo se exportan métricas agregadas y nombres fijos. No se estima T90.
enum RegionalStudy {
  typealias Capture = RegionalCapture
  typealias Ref = RegionalReference

  struct ErrorSummary: Codable, Sendable {
    let observations: Int
    let direct, decoded, codec: Double
    let shared, sharedMin, sharedMax: Double
    let created, removed: Double
    let worsened, improved, uncertain, unchanged: Int
  }
  struct SpatialCheck: Codable, Sendable {
    let state: String
    let windows: Int
    let directMargin, decodedMargin: Double?
    // Solo se informa un mapa si ambas vías lo sostienen bajo perturbaciones.
    let assignment: [Int]?
  }
  struct Summary: Codable, Sendable {
    let schema, origin, uncertainty: String
    let frames, windows: Int
    let levels, changes, centerRing, nearFar: ErrorSummary
    let first, second: SpatialCheck
    let consistency: String
    let support: SupportSummary?
  }

  struct SupportSummary: Codable, Sendable {
    let observations: Int
    let direct, decoded, directWholeError, directCoreError, directBorderError: Double
    let coreCloser, wholeCloser, unresolved: Int
  }

  struct Support {
    private var metrics = Array(repeating:0.0,count:5)
    private var closer = 0, farther = 0, other = 0

    private static func read(_ f:Capture.Frame, _ j:Int) -> (Double,Double)? {
      guard let g = f.coreGreen, g.count==7, let core=g[j], core>0 && core<=255 else { return nil }
      let border = (1521*f.colors[j].g-169*core)/1352
      guard border>0 && border<=255 else { return nil }
      return (2.2*log(core),2.2*log(border))
    }

    mutating func add(_ a:Capture.Frame,_ b:Capture.Frame,_ row:Sample) {
      for j in 0..<7 {
        guard let (core,rim)=Self.read(a,j), let (coreB,rimB)=Self.read(b,j) else { continue }
        let g = row.direct[j], x = row.reference[j], lo = row.low[j], hi = row.high[j]
        metrics[0] += abs(core-rim)
        metrics[1] += abs(coreB-rimB)
        metrics[2] += abs(g-x)
        metrics[3] += abs(core-x)
        metrics[4] += abs(rim-x)
        let d0 = abs(g-lo)-abs(core-lo), d1 = abs(g-hi)-abs(core-hi)
        if min(d0,d1)>1e-12 { closer+=1 }
        else if max(d0,d1) < -1e-12 { farther+=1 }
        else { other+=1 }
      }
    }

    func summary() -> SupportSummary? {
      let n = closer+farther+other
      guard n>0 else { return nil }
      let m = metrics.map { rounded($0/Double(n)) }
      return SupportSummary(observations:n,direct:m[0],decoded:m[1],
                            directWholeError:m[2],directCoreError:m[3],directBorderError:m[4],
                            coreCloser:closer,wholeCloser:farther,unresolved:other)
    }
  }

  /// Incluye solo el error que las dos vías comparten en el mismo sentido.
  /// |d-x| = compartido + retirado. |c-x| = compartido + añadido.
  struct Errors {
    private var total = Array(repeating:0.0,count:6)
    private var worsened = 0, improved = 0, uncertain = 0, unchanged = 0

    mutating func add(_ d:Double, _ c:Double, _ x:Double, _ lo:Double, _ hi:Double) {
      let a = min(d,c), b = max(d,c)
      total[0] += abs(d-x)
      total[1] += abs(c-x)
      total[2] += abs(c-d)
      total[3] += max(0,a-x,x-b)
      total[4] += max(0,a-hi,lo-b)
      total[5] += max(0,a-lo,hi-b)
      let left = abs(c-lo)-abs(d-lo)
      let right = abs(c-hi)-abs(d-hi)
      if abs(c-d) <= 1e-12 { unchanged += 1 }
      else if min(left,right) > 1e-12 { worsened += 1 }
      else if max(left,right) < -1e-12 { improved += 1 }
      else { uncertain += 1 }
    }

    func summary() -> ErrorSummary {
      let n = worsened+improved+uncertain+unchanged
      let m = total.map { $0 / Double(n) }
      return ErrorSummary(observations:n,direct:rounded(m[0]),decoded:rounded(m[1]),codec:rounded(m[2]),
                          shared:rounded(m[3]),sharedMin:rounded(m[4]),sharedMax:rounded(m[5]),
                          created:rounded(max(0,m[1]-m[3])),removed:rounded(max(0,m[0]-m[3])),
                          worsened:worsened,improved:improved,uncertain:uncertain,unchanged:unchanged)
    }
  }

  static func rounded(_ v:Double) -> Double { (v*1e7).rounded()/1e7 }

  // Réplica de la referencia en los tiempos de cámara más extremos y en
  // cada quiebre intermedio. La interpolación en verde es lineal por tramos.
  private static func position(_ rows:[Ref.Source.Row], _ us:Double) -> Int {
    var lo = 0, hi = rows.count-1
    while hi-lo > 1 {
      let k = (lo+hi)/2
      if Double(rows[k].us)<=us { lo = k } else { hi = k }
    }
    return lo
  }

  private static func green(_ rows:[Ref.Source.Row], _ us:Double) -> [Double] {
    let i = position(rows,us)
    let f = (us-Double(rows[i].us))/Double(rows[i+1].us-rows[i].us)
    return zip(rows[i].green,rows[i+1].green).map { $0 + f*($1-$0) }
  }

  private static func features(_ g:[Double], _ other:[Double]) -> [Double] {
    let ring = other[1...4].sorted()
    let centerRing = g[0]/((ring[1]+ring[2])/2)
    return (g + [centerRing,g[5]/other[6]]).map { 2.2*log($0) }
  }

  struct Sample {
    let us: Int64
    let direct, decoded, reference, low, high: [Double]

    func difference(_ previous:Sample) -> Sample {
      Sample(us:us,
             direct:zip(direct,previous.direct).map(-),
             decoded:zip(decoded,previous.decoded).map(-),
             reference:zip(reference,previous.reference).map(-),
             low:zip(low,previous.high).map(-),
             high:zip(high,previous.low).map(-))
    }

    func score(_ i:Int, into errors:inout Errors) {
      errors.add(direct[i],decoded[i],reference[i],low[i],high[i])
    }
  }

  private static func sample(_ a:Capture.Frame, _ b:Capture.Frame, _ source:Ref.Source,
                             _ clock:Ref.Clock, _ radii:[Double]) -> Sample? {
    let t = Double(a.us)
    let extra = Double(source.uncertainty?.timingUS ?? 0)
    let start = clock.time(t-clock.sensitivityUS)-extra
    let end = clock.time(t+clock.sensitivityUS)+extra
    guard start >= clock.externalUS[0], end <= clock.externalUS.last!,
          (a.colors+b.colors).allSatisfy({ $0.usable(1521) }) else { return nil }
    let rows = source.frames
    let x = green(rows,clock.time(t))
    let left = green(rows,start), right = green(rows,end)
    var lo = zip(left,right).map { min($0,$1) }
    var hi = zip(left,right).map { max($0,$1) }
    var i = position(rows,start)+1
    while i < rows.count && Double(rows[i].us) <= end {
      for j in 0..<7 {
        lo[j] = min(lo[j],rows[i].green[j])
        hi[j] = max(hi[j],rows[i].green[j])
      }
      i += 1
    }
    for j in 0..<7 { lo[j] -= radii[j]; hi[j] += radii[j] }
    guard lo.allSatisfy({ $0 > 0 }) else { return nil }
    let d = a.colors.map(\.g), c = b.colors.map(\.g)
    return Sample(us:a.us,direct:features(d,d),decoded:features(c,c),
                  reference:features(x,x),low:features(lo,hi),high:features(hi,lo))
  }

  // El mapa va de zona externa a zona de cámara. Nunca reasigna colores.
  private static let maps: [[Int]] = {
    var output:[[Int]] = []
    func extend(_ a:[Int]) {
      if a.count == 7 { output.append(a); return }
      for i in 0..<7 where !a.contains(i) { extend(a+[i]) }
    }
    extend([])
    return output
  }()

  private static func best(_ rows:[Sample], _ key:KeyPath<Sample,[Double]>) -> (Int,Double) {
    // La asignación nominal mínima se contrasta con TODAS las demás.
    var cost = Array(repeating:0.0,count:49)
    for row in rows {
      let y = row[keyPath:key]
      for j in 0..<7 {
        for k in 0..<7 {
          let v = y[k]-row.reference[j]
          cost[7*j+k] += v*v
        }
      }
    }
    func value(_ map:[Int], _ matrix:[Double]) -> Double {
      var score = 0.0
      for j in 0..<7 { score += matrix[7*j+map[j]] }
      return score
    }
    var selected = 0, minimum = Double.infinity
    for (i,map) in maps.enumerated() {
      let score = value(map,cost)
      if score<minimum { selected = i; minimum = score }
    }
    // La diferencia de cuadrados es afín en el valor de referencia.
    // Para cada alternativa, tomar el extremo que más la favorezca.
    let picked = maps[selected]
    var gap = Array(repeating:0.0,count:49)
    for row in rows {
      let y = row[keyPath:key]
      for j in 0..<7 {
        let b = y[picked[j]]
        for k in 0..<7 {
          let a = y[k]
          let x = a > b ? row.high[j] : row.low[j]
          gap[7*j+k] += (a-b)*(a+b-2*x)
        }
      }
    }
    var margin = Double.infinity
    for (i,map) in maps.enumerated() where i != selected {
      margin = min(margin,value(map,gap))
    }
    return (selected,margin/Double(7*rows.count))
  }

  static func spatial(_ rows:[Sample]) -> SpatialCheck {
    guard rows.count >= 20 else {
      return SpatialCheck(state:"short",windows:rows.count,directMargin:nil,decodedMargin:nil,assignment:nil)
    }
    let (i,a) = best(rows,\.direct)
    let (k,b) = best(rows,\.decoded)
    let supported = i == k && rounded(min(a,b)) > 0
    let state = supported ? (i==0 ? "aligned":"permuted") : "uncertain"
    return SpatialCheck(state:state,windows:rows.count,directMargin:rounded(a),decodedMargin:rounded(b),
                        assignment:supported ? maps[i] : nil)
  }

  /// Usa la referencia solo después de comprobar material, reloj y cobertura.
  static func inspect(_ input:Capture.Report, _ source:Ref.Source) throws -> (Ref.Result, Summary?) {
    let comparison = try Ref.compare(input,source)
    guard comparison.origin != "display" else { return (comparison,nil) }
    let clock = comparison.clock
    let mid = (clock.directUS[0]+clock.directUS.last!)/2
    let radii = source.uncertainty?.greenCodes ?? Array(repeating:0.0,count:7)
    var buffer = [Sample](), first = [Sample](), second = [Sample]()
    var levels = Errors(), changes = Errors(), ring = Errors(), witness = Errors()
    var support = Support()
    var frames = 0, windows = 0
    for (a,b) in zip(input.direct,input.decoded) {
      guard let now = sample(a,b,source,clock,radii) else {
        buffer.removeAll(keepingCapacity:true)
        continue
      }
      frames += 1
      support.add(a,b,now)
      for j in 0..<7 { now.score(j,into:&levels) }
      buffer.removeAll { now.us-$0.us > 275_000 }
      defer { buffer.append(now) }
      guard let prev = buffer.min(by:{ abs(now.us-$0.us-250_000) < abs(now.us-$1.us-250_000) }),
            now.us-prev.us >= 225_000 else { continue }
      windows += 1
      let d = now.difference(prev)
      for j in 0..<7 { d.score(j,into:&changes) }
      d.score(7,into:&ring)
      d.score(8,into:&witness)
      if Double(now.us)<mid { first.append(d) }
      if Double(prev.us)>=mid { second.append(d) }
    }
    guard windows>=20 else { throw Ref.Failure.support }
    let x = spatial(first), y = spatial(second)
    let consistency: String
    if let a = x.assignment, let b = y.assignment {
      consistency = a == b ? x.state : "changed"
    } else {
      consistency = "uncertain"
    }
    let summary = Summary(schema:"capilar-study-271",origin:comparison.origin,
                          uncertainty:source.uncertainty == nil ? "clockOnly":"declaredAndClock",
                          frames:frames,windows:windows,levels:levels.summary(),
                          changes:changes.summary(),centerRing:ring.summary(),nearFar:witness.summary(),
                          first:x,second:y,consistency:consistency,support:support.summary())
    return (comparison,summary)
  }
}

extension RegionalStudy {
  /// Cuando falta la referencia solo se informa del par. No se expone
  /// el intervalo de mayor pérdida, las ganancias ni las marcas de baliza.
  struct PairMetric: Codable, Sendable {
    let usable, windows, informative, reversals, losses: Int
    let contrastMAE: Double?
    init(_ stat:Capture.Statistics) {
      usable = stat.valid
      windows = stat.windows
      informative = stat.informative
      reversals = stat.reversed
      losses = stat.weakened
      contrastMAE = stat.meanAbsoluteError.map(rounded)
    }
  }
  struct PairSummary: Codable, Sendable {
    let schema: String
    let frames, gaps, unlocked, dropped, redWarnings: Int
    let centerRing, nearFar: PairMetric
    init(_ report:Capture.Report) {
      schema = "capilar-pair-271"
      frames = report.direct.count
      gaps = report.gaps
      unlocked = report.unlocked
      dropped = report.cameraDrops
      redWarnings = report.redWarnings
      centerRing = PairMetric(Capture.Spatial.centerRing.analyze(report))
      nearFar = PairMetric(Capture.Spatial.nearFar.analyze(report))
    }
  }

  // Lista cerrada de tipos permitidos en la exportación reducida.
  enum Observation: Sendable {
    case pair(PairSummary)
    case reference(Summary)

    func data() throws -> Data {
      let encoder = JSONEncoder()
      encoder.outputFormatting = [.sortedKeys]
      switch self {
      case .pair(let value): return try encoder.encode(value)
      case .reference(let value): return try encoder.encode(value)
      }
    }
  }
}

import Foundation

enum ReflectionLevel: String, Sendable {
  case balanced = "equilibrado"
  case strict = "estricto"
  case maximum = "maximo"
  case pulp = "pulpejo"
  case anatomy = "anatomia"
  case consensus = "consenso"
  case spatial = "espacial"
  var title: String {
    switch self {
    case .pulp: return "Pulpejo"
    case .anatomy: return "Anatomía"
    case .consensus: return "Consenso"
    case .spatial: return "Espacial"
    case .maximum: return "Máximo"
    case .strict: return "Estricto"
    case .balanced: return "Equilibrado"
    }
  }
  var guidance: String {
    switch self {
    case .pulp: return "Solo cara palmar del dedo. Se excluye el operador y se comprueba el cambio local de color."
    case .anatomy: return "Busca la uña tras la retirada y la sigue hacia atrás. Con punto manual aplica Máximo."
    case .consensus: return "En automático, contrasta el color a dos escalas. Con punto manual aplica Máximo."
    case .spatial: return "Compara el color del centro y su entorno. Uso experimental."
    case .maximum:
      return "Descarta la mayoría de las tomas. Úsalo si priorizas evitar cifras falsas."
    case .strict: return "Prioriza evitar cifras falsas. Puede dejar más tomas sin medir."
    case .balanced: return "Conserva más lecturas. Puede confundir un destello con el retorno."
    }
  }
}

struct CurveAdjustment {
  let model: Forest
  init(_ forest: Forest) throws {
    guard forest.x.count == 269, forest.trees.count == 96 else {
      throw Problem("Modelo de duración 1.8 incompatible.")
    }
    model = forest
  }

  // Solo para lecturas ya aceptadas de Máximo o Consenso. Las columnas espaciales
  // no se usan en el modelo de curva y se mantienen a cero.
  func seconds(visible: Double, reference: Double, color: [Double]) -> Double? {
    guard visible.isFinite, reference.isFinite, reference > 0, visible >= 0.55,
      color.count == 116, color.allSatisfy({ $0.isFinite }) else { return nil }
    let input = [visible, reference-visible, reference] + color + Array(repeating:0.0,count:150)
    let delta = model.score(input)*visible
    guard delta.isFinite else { return nil }
    let cap = min(0.35, 0.18*visible)
    let result=reference+max(-cap,min(cap,delta))
    return result > 0 ? result : nil
  }
}

extension Measurement {
  mutating func addCurve(_ model: CurveAdjustment, in clip: Clip) throws {
    guard seconds >= 0.55 else { return }
    let color = try OpticalReview(self,clip).colorVector()
    curveTime = model.seconds(visible: seconds, reference: bare ?? fromMovement ?? seconds, color: color)
  }
}
enum Decision {
  private static let extra = Result { try CurveAdjustment(resource("curve")) }
  static func resource(_ file: String) throws -> Forest {
    guard let url = Bundle.main.url(forResource: file, withExtension: "json") else {
      throw Problem("Modelo ausente. Reinstala la aplicación.")
    }
    return try JSONDecoder().decode(Forest.self, from: Data(contentsOf: url))
  }
  // Swift inicializa cada recurso una sola vez, incluso en tareas concurrentes.
  // La caché nunca contiene el clip, los puntos ni las mediciones del usuario.
  private static let base = Result { try resource("forest") }
  private static let selection = Result { try resource("quality") }
  private static let footprint = Result { try resource("footprint") }
  private static let timing = Result { try resource("temporal") }
  private static let duration = Result { try resource("duration") }
  private static let spatial = Result { try SpatialFilter(resource("spatial")) }
  private static let reflections = Result {
    guard let file = Bundle.main.url(forResource: "glare", withExtension: "json") else {
      throw Problem("Falta el filtro de luz.")
    }
    return try GlareGate.load(file)
  }
  static func engine() throws -> Engine { Engine(model: try base.get()) }
  static func run(
    _ clip: Clip, url: URL, engine: Engine, point: CGPoint? = nil, trackFrom: Double? = nil,
    level: ReflectionLevel = .strict
  ) throws -> Measurement {
    if level == .pulp {
      guard point == nil, trackFrom == nil else {
        throw Problem("Pulpejo requiere localización automática. No se admite forzar una zona.")
      }
      var result = try Pulp.run(clip,url:url)
      // Las fuentes fuera de la cadencia estudiada conservan la pantalla anterior.
      if let q = result.quality, (1.0/37...1.0/19).contains(q.frame),
         let model = SourceRisk.bundled {
        result.crossingEvidence = CrossingEvidence.evaluate(result)
        let existing = model.review(result)?.accepted == true ||
                       SourceRisk.crossingModel?.crossingSupported(result) == true
        result.localConsensus = !existing && LocalConsensus.accepts(result)
        result.halfSecondCandidate = existing || result.localConsensus
      }
      return result
    }
    guard !clip.traces.isEmpty else {
      throw Problem("Vuelve a abrir el vídeo para preparar las rejillas de este método.")
    }
    let quality = try selection.get()
    guard quality.x.count == 44 else { throw Problem("Modelo de selección incompatible.") }
    let locator = try footprint.get()
    guard locator.x.count == 46, !locator.trees.isEmpty else {
      throw Problem("Modelo de localización incompatible.")
    }
    let temporal = try timing.get()
    guard temporal.x.count == 87, !temporal.trees.isEmpty else {
      throw Problem("Modelo temporal incompatible.")
    }
    let manual = try duration.get()
    guard manual.x.count == 87, !manual.trees.isEmpty else {
      throw Problem("Modelo de dedo sin guante incompatible.")
    }
    let regular = try reflections.get()
    let automatic = point == nil && trackFrom == nil
    let maximum = level == .maximum || level == .consensus || level == .anatomy
    let gate =
      maximum
      ? GlareGate(
        cutoff: regular.cutoff, strict: Consensus.baseline, forest: regular.forest, spectral: regular.spectral)
      : regular
    let runner = MotionEngine(
      engine: engine, quality: quality, locator: locator, calibration: temporal, bareModel: manual,
      glare: gate, strictMode: level != .balanced,
      spatial: level == .spatial ? try spatial.get() : nil,
      corroborate: automatic && (level == .consensus || level == .anatomy))
    do {
      var result: Measurement
      if level == .anatomy && automatic {
        result = try runner.anatomical(clip, url: url)
      } else if let t = trackFrom, let p = point {
        result = try runner.followed(clip, url: url, point: p, at: t)
      } else {
        result = try runner.estimate(clip, url: url, point: point)
      }
      if maximum && automatic {
        try result.addCurve(extra.get(),in:clip)
      }
      if result.recoveredNail { result.lightCheck = "anatomia_retro" }
      else if result.lightCheck != "consenso_ampliado" {
        result.lightCheck = level == .anatomy ? (automatic ? "consenso" : "maximo") : level.rawValue
      }
      return result
    } catch var h as Withdrawal {
      if h.lightCheck != nil { h.lightCheck = level.rawValue }
      throw h
    }
  }
}

extension Measurement {
  func box(at second: Double) -> CGRect? {
    guard let path, let shot else { return area.rect }
    if second < t[shot.lowerBound] - 0.004 || second > t[shot.upperBound - 1] + 0.004 { return nil }
    let j = shot.min(by: { abs(t[$0] - second) < abs(t[$1] - second) }) ?? shot.lowerBound
    return path.boxes[j - shot.lowerBound]
  }

  func export14() -> String {
    if let detail = pulp { return exportPulp(detail) }
    let source = path != nil ? "seguimiento" : contact ? "recuperacion_ajustada" : "general"
    let channel =
      path != nil
      ? "log_GR_seguido_ajustado" : contact ? "log_GR_corregido_y_ajustado" : "verde_filtrado"
    let event = contact ? "reaparicion" : "liberacion"
    var text =
      "version,metodo,t_s,rojo,verde,azul,\(channel),recuperacion_pct,evento,t90_s,inicio_s,fin_s,roi_x,roi_y,roi_ancho,roi_alto,dispersion_s,zonas,indice_forma,referencia,en_plano,correlacion_textura,movimiento_s,desde_movimiento_s,intervalo_calibrado_s,intervalo_sin_guante_s,filtro_luz,ajuste_curva_18_s\n"
    func num(_ x: Double) -> String { String(format: "%.6f", x) }
    let clock = [
      movementIndex.map { num(t[$0]) } ?? "", fromMovement.map(num) ?? "",
      calibrated.map(num) ?? "", bare.map(num) ?? "", lightCheck ?? "", curveTime.map(num) ?? "",
    ]
    let indicators = [seconds, release, end].map(num)
    for (i, rgb) in area.rgb.enumerated() {
      let valid = shot?.contains(i) ?? true
      let label =
        i == c.start
        ? event : (i == movementIndex ? "movimiento" : (i == c.end ? "T90" : ""))
      let pct = valid && i >= c.start ? num(percent(i)) : ""
      let value = valid && (!contact || i >= c.start) ? num(c.smoothed[i]) : ""
      var rect = area.rect
      var ncc = ""
      if let path, let shot, valid {
        rect = path.boxes[i - shot.lowerBound]
        ncc = num(path.quality[i - shot.lowerBound])
      }
      let raw = valid || path == nil ? [rgb.r, rgb.g, rgb.b].map(num) : ["", "", ""]
      let roi =
        valid
        ? [rect.minX, rect.minY, rect.width, rect.height].map { num(Double($0)) }
        : ["", "", "", ""]
      let suffix = [num(spread), String(zones), num(c.score), reference, valid ? "1" : "0", ncc]
      let row =
        ["2.1.16", source, num(t[i])] + raw + [value, pct, label] + indicators + roi + suffix
      text += (row + clock).joined(separator: ",") + "\n"
    }
    return text
  }
}

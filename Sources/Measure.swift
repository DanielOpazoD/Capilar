import Foundation

struct Forest: Decodable {
  let x: [Double]
  let trees: [[[Double]]]
  func score(_ v: [Double]) -> Double {
    var total = 0.0
    for tree in trees {
      var i = 0
      while tree[i][0] >= 0 {
        let n = tree[i]
        i = Int(v[Int(n[0])] <= n[1] ? n[2] : n[3])
      }
      total += tree[i][4]
    }
    return total / Double(trees.count)
  }
}
struct Trace {
  let rect: CGRect
  let rgb: [RGB]
}
struct Clip {
  let time: [Double]
  let traces: [Trace]
  let aspect: Double
  let offset: Double
  var fine: [Trace]
  var sensor: SensorGrid?
  let palm: PalmFrames?
  let step: Double
  var fps: Double { Double(time.count - 1) / time.last! }

  init(time: [Double], traces: [Trace], aspect: Double, offset: Double,
       fine: [Trace] = [], sensor: SensorGrid? = nil, palm: PalmFrames? = nil) {
    self.time = time
    self.traces = traces
    self.aspect = aspect
    self.offset = offset
    self.fine = fine
    self.sensor = sensor
    self.palm = palm
    step = med(zip(time.dropFirst(), time).map(-))
  }
}
struct Candidate {
  let trace: Int, start: Int, end: Int, onset: Int
  let baseline: Double, peak: Double, strength: Double, score: Double
  let smoothed: [Double]
  var unstable = false
  var amplitude: Double { peak - baseline }
}
// Contorno de la máscara tardía transportado por traslación. Coordenadas de pantalla.
struct NailRoute {
  let times: [Double]
  let centers: [CGPoint]
  let perimeter: [CGPoint]
  let agreement: Double
  let separation: Double
  let anchor: Double
  func contour(at t: Double) -> [CGPoint] {
    guard let first = times.first, let last = times.last, t >= first - 0.003, t <= last + 0.003,
      let k = times.indices.min(by: { abs(times[$0]-t) < abs(times[$1]-t) }) else { return [] }
    let p = centers[k]
    return perimeter.map { CGPoint(x: $0.x + p.x, y: $0.y + p.y) }
  }
}

struct PulpTrace {
  let sites:[Pulp.Site]
  let sectorRGB:[[RGB]]
  var identity: FingerReview?
  let spatial:SpatialReview
  let optical:T90.Curve
  var legacy:[Double] {optical.values}
  let quadrants:[[Double]],worst:Double,gains:[Double]?
  let control: [CGRect]
  let color: [Double]
  let clipped: [Double]
  let crease: Double
  let hasRest: Bool
  let restDifference: Double?
  let flags: String
  let earlyConflict:Bool, possibleFlash:Bool, flashSpectrum:Bool, chromatic:Bool, ambiguousLight:Bool, unbalancedMask:Bool, competingTip:Bool, maskSpectrum:Bool
}
struct Measurement {
  // Comparación voluntaria. No altera el cruce, el intervalo ni el CSV.
  var halfSecondCandidate: Bool? = nil
  var localConsensus = false
  var crossingEvidence: CrossingEvidence? = nil
  var pointSupport: PointSupport.Result? = nil
  var colorEstimate: ColorEnvelope.Output? = nil
  var motorReview: MotorReview? = nil
  var quality: RecoveryQuality? = nil
  var pulp: PulpTrace? = nil
  var nail: NailRoute? = nil
  var recoveredNail = false
  let c: Candidate
  let t: [Double]
  let area: Trace
  let spread: Double
  let zones: Int
  var contact = false
  var local = false
  var shot: Range<Int>? = nil
  var path: Trajectory? = nil
  var movementIndex: Int? = nil
  var calibrated: Double? = nil
  var bare: Double? = nil
  var lightCheck: String? = nil
  var curveTime: Double? = nil
  var reference: String { path?.reference ?? (local ? "meseta_local" : "reposo_previo") }
  var release: Double { t[c.start] }
  // El fotograma de confirmación sigue siendo c.end. Interpolar solo
  // el cruce visible entre sus dos muestras contiguas. La retirada
  // conserva el sello temporal del primer movimiento observado.
  var end: Double {
    let j=c.end
    guard pulp != nil, j>c.start else {return t[j]}
    let left=percent(j-1),right=percent(j)
    return T90.interpolate(t[j-1], t[j], left: left, right: right)
  }
  var seconds: Double { end - release }
  func percent(_ i: Int) -> Double { (c.peak - c.smoothed[i]) * 100 / c.amplitude }
  func csv() -> String {
    let r = area.rect
    let channel = contact ? "log_G_R_x100_filtrado" : "verde_filtrado"
    let labelStart = contact ? "reaparicion" : "liberacion"
    var s =
      "version,t_s,rojo,verde,azul,\(channel),recuperacion_pct,evento,t90_s,\(labelStart)_s,fin_s,roi_x,roi_y,roi_ancho,roi_alto,dispersion_s,zonas,indice_modelo,referencia,en_plano\n"
    let suffix = [
      seconds, release, end, r.minX, r.minY, r.width, r.height, spread, Double(zones), c.score,
    ].map { String(format: "%.6f", $0) }.joined(separator: ",")
    for (i, v) in area.rgb.enumerated() {
      let label =
        i == c.start
        ? labelStart : (contact && i == c.onset) ? "retirada" : (i == c.end ? "T90" : "")
      let valid = shot?.contains(i) ?? true
      let pct = i < c.start || !valid ? "" : String(format: "%.3f", percent(i))
      s +=
        "1.2,"
        + [t[i], v.r, v.g, v.b, c.smoothed[i]].map { String(format: "%.5f", $0) }.joined(
          separator: ",") + ",\(pct),\(label),\(suffix),\(reference),\(valid ? 1 : 0)\n"
    }
    return s
  }
}
struct Engine {
  let model: Forest
  func analyze(_ clip: Clip, point: CGPoint? = nil) throws -> Measurement {
    let t = clip.time
    let dt = clip.step
    guard t.count >= 35, t.last! >= 2.3, dt > 0, dt <= 0.085 else {
      throw Problem(
        "Faltan fotogramas. Usa un video a velocidad normal de al menos 12 fps con la maniobra completa."
      )
    }
    func frames(_ secs: Double) -> Int { max(1, Int((secs / dt).rounded())) }
    let n = t.count
    let w = frames(0.6)
    let lag = frames(0.15)
    guard n > 3 * w + lag + 5 else {
      throw Problem("Video demasiado corto para medir la recuperación.")
    }
    var candidates = [Candidate]()
    var failure = 0
    for (index, trace) in clip.traces.enumerated() {
      if let point,
        !trace.rect.insetBy(dx: -trace.rect.width * 0.32, dy: -trace.rect.height * 0.32).contains(
          point)
      {
        continue
      }
      let a = trace.rgb
      let first = a[0..<w].reduce(RGB(), +) / Double(w)
      guard first.g > 22, first.g < 235, first.r > first.g * 1.025, first.r < 251,
        first.b < first.r * 1.1
      else { continue }
      let noise = med(a.prefix(w).map { abs($0.g - first.g) })
      guard noise < 3.5, a.prefix(w).filter({ $0.delta(first) > 8 }).count <= w / 5 else {
        continue
      }
      let threshold = max(2.3, noise * 4.5)
      guard
        let changed = (w..<(n - w)).first(where: {
          a[$0].delta(first) > threshold && a[$0 + 1].delta(first) > threshold
        })
      else { continue }
      guard changed + w < n - w else { continue }
      failure = max(failure, 1)
      let base = a[(changed - w)..<changed].reduce(RGB(), +) / Double(w)
      var best = 0.0
      var edge = 0
      // Buscar la reaparición de la superficie después de una oclusión.
      for i in (changed + w)..<(n - w) {
        let jump = a[i].delta(a[i - lag])
        let value = jump - 0.45 * a[i].delta(base)
        if value > best && a[i].g > base.g - 2 && a[i].r > base.r * 0.76 {
          best = value
          edge = i
        }
      }
      let hidden = best > max(6, noise * 7) && edge > 0 && a[edge - lag].delta(base) > best * 0.6
      let k = max(1, frames(0.055))
      var g = a.map(\.g)
      var sum = [0.0]
      for v in g { sum.append(sum.last! + v) }
      for i in k..<(n - k) { g[i] = (sum[i + k + 1] - sum[i - k]) / Double(2 * k + 1) }
      var start = 0
      if hidden {
        let lo = max(changed + w, edge - lag)
        let hi = min(n - w, edge + frames(0.38))
        guard hi > lo else { continue }
        let top = (lo...hi).map { g[$0] }.max()!
        start = (lo...hi).first { g[$0] >= top - max(0.22, (top - base.g) * 0.035) }!
      } else {
        // Compresión visible: localizar el final de la meseta.
        let lo = changed + w
        guard lo < n - w else { continue }
        let maxIndex = (lo..<(n - w)).max { g[$0] < g[$1] }!
        let top = g[maxIndex]
        guard top > base.g + threshold else { continue }
        let tol = max(0.4, 0.065 * (top - base.g))
        var j = maxIndex
        while j < n - w && g[j] > top - tol { j += 1 }
        start = max(maxIndex, j - 1)
        guard
          g[(start - w)..<start].filter({ $0 > base.g + 0.6 * (top - base.g) }).count >= w * 2 / 3
        else { continue }
      }
      guard start >= changed + w, start < n - w,
        a[(start - w)..<(start - lag)].filter({ $0.delta(base) > threshold * 0.75 }).count
          >= (w - lag) * 2 / 3
      else { continue }
      failure = max(failure, 2)
      let peak = g[start]
      let amp = peak - base.g
      let idx = min(start + k, n - 1)
      let post = a[idx...min(n - 1, start + lag)].reduce(RGB(), +) / Double(lag - k + 1)
      let chroma = log(max(post.g, 1) / base.g) - log(max(post.r, 1) / base.r)
      guard amp > max(1.9, noise * 5), peak < 248, chroma > max(0.006, 0.22 * amp / base.g),
        a[idx].r < 252, abs(a[idx].r - base.r) < max(18, amp * 1.35)
      else { continue }
      failure = max(failure, 3)
      let limit = base.g + 0.10 * amp
      let hold = frames(0.24)
      var end = 0
      for i in (start + 1)..<(n - hold) where g[i] <= limit {
        if g[i..<(i + hold)].filter({ $0 <= limit + 0.035 * amp }).count * 5 >= hold * 4 {
          end = i
          break
        }
      }
      guard end > start, t[end] - t[start] >= 0.24, t.last! - t[end] >= 0.35 else { continue }
      guard (changed...end).allSatisfy({ t[$0] - t[$0 - 1] < max(0.115, dt * 2.6) }) else {
        continue
      }
      failure = max(failure, 4)
      var j = start
      let features = model.x.map { x -> Double in
        let sec = t[start] + x * (t[end] - t[start])
        while j < n - 1 && t[j] < sec { j += 1 }
        return (g[j] - base.g) / amp
      }
      let score = model.score(features)
      guard score > 0.58, features.prefix(8).allSatisfy({ $0 > -0.12 && $0 < 1.29 }) else {
        continue
      }
      let compressed = a[start - w / 2]
      let covered = compressed.delta(base) > max(14, amp * 1.35) && abs(compressed.r - base.r) > 12
      guard
        covered
          || (abs(post.r - base.r) < 0.42 * amp && abs(compressed.r - base.r) < 0.5 * amp
            && compressed.g > base.g + 0.45 * amp)
      else { continue }
      let strength = (covered ? 1.4 : 1.0) * score * sqrt(min(24, amp)) * min(1.0, chroma / 0.025)
      candidates.append(
        Candidate(
          trace: index, start: start, end: end, onset: changed, baseline: base.g, peak: peak,
          strength: strength, score: score, smoothed: g))
    }
    let reasons = [
      "No se distinguió una zona de piel estable. Incluye un segundo inicial en reposo y evita reflejos.",
      "No se distinguió una compresión sostenida seguida de liberación. Graba una sola maniobra con el dedo inmóvil.",
      "El cambio de color fue débil o compatible con iluminación. Evita sombras y fija la exposición.",
      "No se confirmó el retorno al 90 %. Graba más tiempo después de soltar y evita cortes.",
      "La curva es irregular o hay saltos de imagen. Comprueba el movimiento y la zona de medición.",
    ]
    func support(_ c: Candidate) -> Double {
      let box = clip.traces[c.trace].rect
      var sum = c.strength
      for p in candidates where abs(t[p.start] - t[c.start]) < 0.32 {
        let z = clip.traces[p.trace].rect
        if abs(box.midX - z.midX) < box.width * 1.75 && abs(box.midY - z.midY) < box.height * 1.75 {
          sum += p.strength * 0.42
        }
      }
      return sum
    }
    guard let best = candidates.map({ ($0, support($0)) }).max(by: { $0.1 < $1.1 })?.0 else {
      throw Problem(reasons[failure])
    }
    let r = clip.traces[best.trace].rect
    let group = candidates.filter { p in
      let z = clip.traces[p.trace].rect
      return abs(t[p.start] - t[best.start]) < 0.32 && abs(r.midX - z.midX) < r.width * 1.75
        && abs(r.midY - z.midY) < r.height * 1.75 && p.strength >= best.strength * 0.49
    }
    guard group.count >= 2 || (point != nil && group.count == 1 && best.score > 0.85) else {
      throw Problem(
        "Solo una zona mostró recuperación. Acerca el encuadre o selecciona el centro de la zona comprimida."
      )
    }
    let values = group.map { t[$0.end] - t[$0.start] }
    let center = med(values)
    let spread = med(values.map { abs($0 - center) })
    guard spread < min(0.80, max(0.40, center * 0.29)) else {
      throw Problem("Las zonas vecinas discrepan. Revisa el movimiento y el encuadre.")
    }
    let chosen = group.min { a, b in
      abs(t[a.end] - t[a.start] - center) - 0.05 * a.strength < abs(t[b.end] - t[b.start] - center)
        - 0.05 * b.strength
    }!
    return Measurement(
      c: chosen, t: t, area: clip.traces[chosen.trace], spread: spread, zones: group.count)
  }
}

// El movimiento óptico acota la retirada. La pérdida de presión mecánica no es observable.
extension Engine {
  func legacyContact(_ clip: Clip, point: CGPoint? = nil) throws -> Measurement {
    let t = clip.time
    let n = t.count
    let dt = clip.step
    guard dt > 0, dt < 0.085, t.last! > 2.75 else {
      throw Problem("Usa un clip con reposo previo y al menos 12 fps.")
    }
    func f(_ s: Double) -> Int { max(1, Int((s / dt).rounded())) }
    let w = f(0.65)
    let k = f(0.045)
    let hold = f(0.23)
    let lag = f(0.18)
    guard n > 4 * w + 2 else { throw Problem("Falta tiempo de observación.") }
    let moved = clip.traces.filter { trace in
      let initial = trace.rgb.prefix(w).reduce(RGB(), +) / Double(w)
      let final = trace.rgb.suffix(w).reduce(RGB(), +) / Double(w)
      return initial.delta(final) > 22
    }
    guard Double(moved.count) / Double(clip.traces.count) < 0.08 else {
      throw Problem(
        "El encuadre, el dedo o la luz cambiaron entre el inicio y el final. Mantén el dedo examinado apoyado."
      )
    }
    var pool = [Candidate]()
    var seen = false
    for (index, trace) in clip.traces.enumerated() {
      let r = trace.rect
      if let point, !r.insetBy(dx: -r.width * 0.75, dy: -r.height * 0.75).contains(point) {
        continue
      }
      let a = trace.rgb
      func mean(_ lo: Int, _ hi: Int) -> RGB { a[lo..<hi].reduce(RGB(), +) / Double(hi - lo) }
      let first = mean(0, w)
      let last = mean(n - w, n)
      guard first.r > first.g * 1.04, first.g > 28, first.r < 248, first.b < first.r,
        first.delta(last) < 12,
        a.prefix(w).filter({ $0.delta(first) > 7 }).count <= w / 6
      else { continue }
      let diff = a.map { $0.delta(first) }
      // La zona debe cambiar al entrar el operador, permanecer cubierta y volver a la apariencia inicial.
      var edge = 0
      var strength = 0.0
      for i in (2 * w)..<(n - w) where diff[i - lag] > 12 && diff[i] < max(29, diff[i - lag] * 0.65)
      {
        let delta = a[i - lag].delta(a[i])
        let s = delta - 0.35 * diff[i]
        if s > strength && diff[(i - w)..<(i - lag)].filter({ $0 > 10 }).count * 4 >= (w - lag) * 3
        {
          strength = s
          edge = i
        }
      }
      guard strength > 9, edge > 0 else { continue }
      let covered = mean(edge - w, edge - lag)
      guard covered.r > 38, covered.g > 22, covered.r > covered.g * 0.96, covered.delta(first) > 11
      else { continue }
      seen = true
      let base = 100 * log(first.g / first.r)
      let value = a.map { 100 * log(max(1, $0.g) / max(1, $0.r)) }
      let noise = med(value.prefix(w).map { abs($0 - base) })
      guard noise < 0.75, abs(100 * log(max(1, last.g) / max(1, last.r)) - base) < 1.6 else {
        continue
      }
      var y = value
      for i in k..<(n - k) { y[i] = value[(i - k)...(i + k)].reduce(0, +) / Double(2 * k + 1) }
      let gate = max(5.0, 0.20 * covered.delta(first))
      var move = edge - lag
      while move > edge - w && a[move].delta(covered) > gate { move -= 1 }
      while move < edge && a[move].delta(covered) <= gate { move += 1 }
      let stop = min(n - w, edge + f(0.30))
      var start = 0
      for i in max(move, edge - lag)...stop {
        let post = mean(i, i + lag)
        guard abs(post.r - first.r) < max(9, first.r * 0.065), post.b < first.b + 28,
          post.g >= first.g - 1,
          abs(a[i].r - post.r) < 7, a[i].delta(a[i + k]) < 8,
          abs(a[i].r - first.r) < max(11, first.r * 0.07)
        else { continue }
        if start == 0 || y[i] > y[start] + 0.18 { start = i }
      }
      guard start > 0, t[start] - t[move] <= 0.48 else { continue }
      let amp = y[start] - base
      guard amp > max(1.4, noise * 5), amp < 32 else { continue }
      let cutoff = base + amp * 0.10
      var end = 0
      for i in start + 1..<(n - hold) where y[i] <= cutoff {
        if y[i..<(i + hold)].filter({ $0 <= cutoff + amp * 0.04 }).count * 5 >= hold * 4 {
          end = i
          break
        }
      }
      guard end > start, t[end] - t[start] > 0.28, t.last! - t[end] > 0.38,
        (move...end).allSatisfy({ t[$0] - t[$0 - 1] < max(0.115, dt * 2.6) }),
        (start...end).allSatisfy({ abs(a[$0].r - first.r) < max(15, first.r * 0.1) })
      else { continue }
      var j = start
      let features = model.x.map { x -> Double in
        while j < n - 1 && t[j] < t[start] + x * (t[end] - t[start]) { j += 1 }
        return (y[j] - base) / amp
      }
      let greenGain = mean(start, start + lag).g - first.g
      guard greenGain > 1.5 else { continue }
      let score = model.score(features)
      guard score > 0.58, features.prefix(8).allSatisfy({ $0 > -0.12 && $0 < 1.27 }) else {
        continue
      }
      pool.append(
        Candidate(
          trace: index, start: start, end: end, onset: move, baseline: base, peak: y[start],
          strength: score * sqrt(amp) * min(greenGain, 20), score: score, smoothed: y))
    }
    var chosen: Measurement?
    var high = 0.0
    for c in pool {
      let zone = clip.traces[c.trace]
      let g = pool.filter { p in
        let z = clip.traces[p.trace].rect
        return abs(t[c.start] - t[p.start]) < 0.24 && abs(zone.rect.midX - z.midX) < 1.75 * z.width
          && abs(zone.rect.midY - z.midY) < 1.75 * z.height && p.strength > c.strength * 0.45
      }
      guard g.count >= 2 else { continue }
      let v = g.map { t[$0.end] - t[$0.start] }
      let middle = med(v)
      let spread = med(v.map { abs($0 - middle) })
      let diff = abs(t[c.end] - t[c.start] - middle)
      guard spread < min(0.8, max(0.35, middle * 0.28)), diff < max(0.38, middle * 0.25) else {
        continue
      }
      let weight = g.reduce(0.0) { $0 + $1.strength } * 0.035 + c.strength - 5 * diff
      if weight > high {
        high = weight
        chosen = Measurement(c: c, t: t, area: zone, spread: spread, zones: g.count, contact: true)
      }
    }
    guard let chosen else {
      throw Problem(
        seen
          ? "La piel quedó oculta, se desplazó o faltó una recuperación clara. Retira el dedo del operador de una vez, sin arrastrar el dedo examinado."
          : "No se distinguió la retirada del dedo. Incluye el reposo previo, el contacto y varios segundos después de retirar el dedo."
      )
    }
    return chosen
  }
}

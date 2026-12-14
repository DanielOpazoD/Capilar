import Foundation

// Mide una maniobra completa de oclusión y retirada. Para el modo sobre dedo,
// el punto temporal cero siempre es óptico. No se extrapola el tramo oculto.
private func gr(_ p: RGB) -> Double { 100 * log(max(1, p.g) / max(1, p.r)) }
private func mean(_ v: [RGB], _ r: Range<Int>) -> RGB { v[r].reduce(RGB(), +) / Double(r.count) }
private func avg(_ v: [Double], _ r: Range<Int>) -> Double { v[r].reduce(0, +) / Double(r.count) }
private func smooth(_ v: [Double], _ k: Int) -> [Double] {
  var sum = [0.0]
  for x in v { sum.append(sum.last! + x) }
  return v.indices.map { i in
    let a = max(0, i - k)
    let b = min(v.count, i + k + 1)
    return (sum[b] - sum[a]) / Double(b - a)
  }
}

// Ajuste isotónico decreciente (PAVA). Reduce recortes prematuros por un
// fotograma oscuro, sin imponer una constante exponencial al tejido.
private func isotonic(_ y: inout [Double], _ range: Range<Int>) {
  var blocks = [(Double, Int)]()
  for i in range {
    var value = y[i]
    var count = 1
    while let last = blocks.last, last.0 < value {
      blocks.removeLast()
      let size = count + last.1
      value = (value * Double(count) + last.0 * Double(last.1)) / Double(size)
      count = size
    }
    blocks.append((value, count))
  }
  var i = range.lowerBound
  for (value, size) in blocks {
    for j in i..<(i + size) { y[j] = value }
    i += size
  }
}

// Ajuste robusto de la recuperación normalizada. Se parte del cruce observado.
// T es el tiempo hasta 10 % residual. p permite curvaturas rápidas o lentas.
// Pérdida robusta y límites físicos del plano. No hay ajuste bajo la oclusión.
func recover(
  _ t: [Double], _ y: [Double], _ start: Int, _ end: Int, _ stop: Int, _ base: Double,
  _ amplitude: Double
) -> (Double, Double, Double) {
  let observed = t[end] - t[start]
  var u = log(observed)
  var v = log(1.2)
  let last = (end..<stop).first(where: { t[$0] - t[start] > observed * 1.70 + 0.35 }) ?? stop
  let points = stride(from: start + 1, to: last, by: max(1, (last - start) / 60)).map {
    (log(t[$0] - t[start]), (y[$0] - base) / amplitude)
  }
  var residual = 0.0
  for _ in 0..<7 {
    var aa = 0.05
    var bb = 0.08
    var ab = 0.0
    var ax = 0.05 * (log(observed) - u)
    var bx = 0.08 * (log(1.2) - v)
    residual = 0
    let power = exp(v)
    for (logTime, measured) in points {
      let scale = power * (logTime - u)
      let z = 2.302585093 * exp(scale)
      let prediction = exp(-z)
      let error = measured - prediction
      let weight = 1 / sqrt(1 + pow(error / 0.085, 2))
      let a = power * z * prediction
      let b = -scale * z * prediction
      aa += weight * a * a
      bb += weight * b * b
      ab += weight * a * b
      ax += weight * a * error
      bx += weight * b * error
      residual += abs(error)
    }
    let det = max(1e-8, aa * bb - ab * ab)
    u += min(0.38, max(-0.38, (ax * bb - bx * ab) / det))
    v += min(0.32, max(-0.32, (bx * aa - ax * ab) / det))
    u = min(log(observed * 1.42), max(log(observed * 0.65), u))
    v = min(log(2.3), max(log(0.65), v))
  }
  return (exp(u), exp(v), residual / Double(max(1, points.count)))
}

struct Site {
  let c: Candidate
  let r: CGRect
  let features: [Double]
}

struct Detection {
  let sites: [Site]
  let window: Range<Int>
  let event: Double
  let mask: Double
  let clip: Clip

  func estimate(quality: Forest?, cutoff: Double = 0.2) throws -> Measurement {
    let t = clip.time
    var best: Measurement?
    var rank = 0.0
    let evidence = sites.map { quality?.score($0.features) ?? 1 }
    let weights = sites.indices.map { sites[$0].c.strength * (0.28 + 0.72 * evidence[$0]) }
    for (i, site) in sites.enumerated() where evidence[i] >= cutoff {
      let c = site.c
      let group = sites.indices.filter { k in
        let p = sites[k]
        return evidence[k] >= cutoff * 0.75 && abs(t[c.start] - t[p.c.start]) <= 0.24
          && hypot(
            (p.r.midX - site.r.midX) / site.r.width, (p.r.midY - site.r.midY) / site.r.height)
            <= 2.9
          && weights[k] >= weights[i] * 0.32
      }
      guard group.count >= 3 else { continue }
      let durations = group.map { t[sites[$0].c.end] - t[sites[$0].c.start] }
      let reference = med(durations)
      let dispersion = med(durations.map { abs($0 - reference) })
      let err = abs(t[c.end] - t[c.start] - reference)
      guard dispersion <= max(0.22, 0.23 * reference), err <= max(0.15, reference * 0.16) else {
        continue
      }
      let support = group.reduce(0.0) { $0 + weights[$1] } / sqrt(Double(group.count))
      let score = (support + weights[i] * 2.0) / (1 + 2 * dispersion + 3 * err)
      if score > rank {
        rank = score
        best = Measurement(
          c: c, t: t, area: clip.fine[c.trace], spread: dispersion, zones: group.count,
          contact: true, local: false, shot: window)
      }
    }
    guard let best else {
      throw Problem(
        "El movimiento está localizado pero la recuperación no concuerda entre zonas. Revisa la luz, el encuadre y el tiempo posterior a la retirada."
      )
    }
    if quality != nil {
      // El modelo prioriza zonas pero no puede rescatar por sí solo un resultado
      // que no se sostiene al retirar su ponderación.
      let simple = try estimate(quality: nil)
      let distance = hypot(
        (simple.area.rect.midX - best.area.rect.midX) * max(1, clip.aspect),
        (simple.area.rect.midY - best.area.rect.midY) * max(1, 1 / clip.aspect))
      let nearMargin =
        min(
          best.area.rect.midX, 1 - best.area.rect.midX, best.area.rect.midY, 1 - best.area.rect.midY
        ) < 0.10
      guard best.c.score >= 0.55, best.spread <= 0.50, !nearMargin, distance <= 0.10,
        abs(simple.release - best.release) <= 0.25,
        abs(simple.seconds - best.seconds) <= max(0.55, best.seconds * 0.25)
      else {
        throw Problem(
          "Los métodos discrepan en la zona, el inicio o la duración. Verifica la retirada y el encuadre."
        )
      }
    }
    return best
  }
}

extension Engine {
  func detect(_ clip: Clip, point: CGPoint? = nil) throws -> Detection {
    let t = clip.time
    let dt = clip.step
    let n = t.count
    guard n > 32, dt > 0, dt < 0.085, !clip.fine.isEmpty else {
      throw Problem("Faltan fotogramas o la frecuencia es menor de 12 fps.")
    }
    func f(_ seconds: Double) -> Int { max(1, Int((seconds / dt).rounded())) }
    var cuts = [0]
    for i in 1..<n {
      let jumps = clip.traces.filter { $0.rgb[i].delta($0.rgb[i - 1]) > 31 }
      if jumps.count * 100 > clip.traces.count * 62 { cuts.append(i) }
    }
    cuts.append(n)
    let segments = zip(cuts, cuts.dropFirst()).map { $0..<$1 }
    let part = segments.max {
      t[$0.upperBound - 1] - t[$0.lowerBound] < t[$1.upperBound - 1] - t[$1.lowerBound]
    }!
    let a = part.lowerBound
    let b = part.upperBound
    let w = f(0.65)
    let k = f(0.045)
    guard part.count > f(3.05), part.count > 4 * w + 3 else {
      throw Problem("Se necesita reposo previo, contacto y recuperación en un plano continuo.")
    }
    let pre = a..<(a + w)
    let post = b - w..<b
    // Señales de control remotas. Se estiman ganancia de exposición y balance
    // de color por medianas espaciales, independientemente de la zona elegida.
    let all = clip.traces
    let start = all.map { mean($0.rgb, pre) }
    let final = all.map { mean($0.rgb, post) }
    let stable = all.indices.filter {
      start[$0].delta(final[$0]) < 24 && start[$0].r > 22 && start[$0].g > 20 && start[$0].r < 249
    }
    let moved = all.indices.filter { start[$0].delta(final[$0]) > 26 }.count
    guard moved * 100 < all.count * 17, stable.count > 14 else {
      throw Problem("Cambió la posición o la iluminación entre el reposo y el final.")
    }
    var white = [Double](repeating: 0, count: n)
    var gain = [Double](repeating: 1, count: n)
    var diff = [Double](repeating: 0, count: n)
    for j in part {
      if j % 32 == 0 { try Task.checkCancellation() }
      white[j] = med(stable.map { gr(all[$0].rgb[j]) - gr(start[$0]) })
      gain[j] = min(1.6, max(0.63, med(stable.map { all[$0].rgb[j].r / start[$0].r })))
      var value = 0.0
      for l in stable {
        let current = all[l].rgb[j] / gain[j]
        let change = max(abs(current.r - start[l].r), abs(current.b - start[l].b) * 0.80)
        value += min(1, max(0, (change - 9) / 38))
      }
      diff[j] = value / Double(stable.count)
    }
    let energy = smooth(diff, k)
    let broad = f(0.37)
    let lag = f(0.16)
    var bestEdge = 0.0
    var edge = 0
    var edges = [(Int, Double)]()
    for i in (a + 2 * w)..<(b - w - lag) {
      let before = avg(energy, i - w..<i - lag)
      let after = avg(energy, i + lag..<i + w)
      let mark = (before - after) * 0.6 + (energy[i - lag] - energy[i + lag]) * 0.4
      if mark > bestEdge {
        bestEdge = mark
        edge = i
      }
      if mark > 0.010 { edges.append((i, mark)) }
    }
    guard bestEdge > 0.009, edge >= a + 2 * w, edge + f(0.85) < b else {
      throw Problem("No se encontró una retirada sostenida tras el contacto.")
    }
    guard !edges.contains(where: { abs(t[$0.0] - t[edge]) > 1.15 && $0.1 > bestEdge * 0.50 }) else {
      throw MultipleEvents()
    }
    let window = edge - f(0.92)..<edge - broad
    let level = avg(energy, window)
    let quiet = avg(energy, pre)
    guard level - quiet > 0.008, avg(energy, post) < level * 0.82 else {
      throw Problem("Falta una secuencia clara de reposo, presión y retirada.")
    }
    let dwell = energy[(edge - w)..<(edge - lag)].filter { $0 > quiet + (level - quiet) * 0.5 }
      .count
    guard dwell * 5 >= window.count * 4 else { throw Problem("El contacto no fue estable.") }

    let baselineExposure = med(Array(white[pre]))
    let finalExposure = med(Array(white[post]))
    let maskStart = max(a + w, edge - broad)
    let maskEnd = min(b - w - 2, edge + f(0.57))
    guard maskStart < maskEnd else { throw Problem("Se necesita más video tras la retirada.") }
    let hold = f(0.21)
    let early = f(0.13)
    let quietTime = f(0.40)
    var sites = [Site]()
    // La punta que presiona deja una silueta asimétrica. Su prolongación
    // hacia la mano bloquea más tejido en una dirección. La luz global no.
    let distances = clip.fine.map { z in mean(z.rgb, pre).delta(mean(z.rgb, window)) }
    struct Landmark {
      let near, asymmetry, surround: Double
    }
    func landmark(_ rect: CGRect) -> Landmark {
      var dx = 0.0
      var dy = 0.0
      var weight = 0.0
      var area = 0.0
      var disk = 0.0
      var center = 0.0
      for (j, z) in clip.fine.enumerated() {
        let x = (z.rect.midX - rect.midX) * max(1, clip.aspect)
        let y = (z.rect.midY - rect.midY) * max(1, 1 / clip.aspect)
        let radius = hypot(x, y)
        if radius > 0.28 { continue }
        let covered = min(1, max(0, (distances[j] - 10) / 21))
        if radius < 0.068 {
          disk += 1
          center += covered
          continue
        }
        dx += covered * x / radius
        dy += covered * y / radius
        weight += covered
        area += 1
      }
      return Landmark(
        near: center / max(1, disk), asymmetry: hypot(dx, dy) / max(1, weight),
        surround: weight / max(1, area))
    }
    for (index, z) in clip.fine.enumerated() {
      if index % 128 == 0 { try Task.checkCancellation() }
      let r = z.rect
      if let point,
        hypot(
          (r.midX - point.x) * max(1, clip.aspect), (r.midY - point.y) * max(1, 1 / clip.aspect))
          > 0.095
      {
        continue
      }
      let raw = z.rgb
      let first = mean(raw, pre)
      let last = mean(raw, post)
      guard first.r > first.g * 1.03, first.r > first.b * 1.03, first.r < 249, first.g > 23,
        first.delta(last) < max(16, first.r * 0.11), last.r > last.g * 1.02, last.g > 21
      else { continue }
      let before = gr(first) - baselineExposure
      let final = gr(last) - finalExposure
      guard abs(before - final) < 2.3 else { continue }
      let covered = mean(raw, window)
      let displacement = covered.delta(first)
      let disturbance = raw[window].filter { $0.delta(first) > 9 }.count
      guard displacement > 10, disturbance * 4 >= window.count * 3 else { continue }
      let priorNoise = med(raw[window].map { $0.delta(covered) })
      guard priorNoise < max(12, displacement * 0.48) else { continue }
      // El operador se retira después de un período con aspecto diferente.
      // Favorecer el último salto de color que conduce a la apariencia en reposo.
      let jump = f(0.105)
      var movement = 0.0
      var landing = 0
      for j in maskStart...maskEnd {
        let old = raw[j - jump] / gain[j - jump]
        let now = raw[j] / gain[j]
        let previous = old.delta(first)
        let current = now.delta(first)
        let change = old.delta(now)
        let force = change + 0.42 * previous - 0.96 * current
        if force > movement && current < max(42, 0.62 * previous) {
          movement = force
          landing = j
        }
      }
      guard movement > 6 else { continue }
      let base = 0.55 * before + 0.45 * final
      let preNoise = med(pre.map { abs(gr(raw[$0]) - white[$0] - before) })
      let tailNoise = med(post.map { abs(gr(raw[$0]) - white[$0] - final) })
      guard preNoise < 1.5, tailNoise < 1.5 else { continue }
      let values = raw.indices.map { gr(raw[$0]) - white[$0] }
      var y = smooth(values, k)
      var startIndex = 0
      var peak = -Double.infinity
      let landingStart = max(maskStart, landing - k)
      let landingEnd = min(maskEnd, landing + f(0.30))
      for j in landingStart...landingEnd {
        guard j + early + k < b, abs(raw[j].r / gain[j] - first.r) < max(11, first.r * 0.076),
          abs(raw[j].b / gain[j] - first.b) < max(28, first.b * 0.26),
          abs(raw[j].r / gain[j] - raw[j + k].r / gain[j + k]) < 9,
          raw[j].r < 251, raw[j].g < 249
        else { continue }
        guard
          (j...j + early).allSatisfy({
            abs(raw[$0].r / gain[$0] - first.r) < max(15, first.r * 0.095)
          })
        else { continue }
        let forward = avg(values, j..<j + k + 1)
        let stable = avg(values, j..<j + early)
        guard abs(forward - values[j]) < 3, forward - stable < max(3, 0.23 * (forward - base))
        else { continue }
        let v = 0.55 * forward + 0.45 * stable
        if v > peak + 0.50 {
          peak = v
          startIndex = j
        }
      }
      let i = startIndex
      guard i > 0, i + hold + quietTime < b else { continue }
      let noise = max(preNoise, tailNoise, 0.20)
      let maxLevel = avg(values, i..<i + k + 1)
      let amp = maxLevel - base
      guard amp > max(1.35, 4.5 * noise), amp < 31, abs(before - final) < max(1.35, amp * 0.26)
      else { continue }
      for j in i..<i + k { y[j] = avg(values, i..<(j + k + 1)) }
      let unfiltered = y
      isotonic(&y, i + 1..<b)
      let threshold = base + amp * 0.1
      var end = 0
      for j in i + 1..<(b - hold) where y[j] <= threshold {
        let ok = y[j..<j + hold].filter { $0 < threshold + max(noise, 0.05 * amp) }.count
        if ok * 5 >= hold * 4 {
          end = j
          break
        }
      }
      guard end > i, t[end] - t[i] > 0.20, b - end > quietTime,
        (i...end).allSatisfy({ t[$0] - t[$0 - 1] < max(0.12, dt * 2.6) })
      else { continue }
      let observed = end
      let (duration, power, loss) = recover(t, unfiltered, i, end, b, base, amp)
      guard loss < 0.145, let fitted = (i + 1..<b).first(where: { t[$0] - t[i] >= duration }),
        fitted + quietTime < b, (i...fitted).allSatisfy({ t[$0] - t[$0 - 1] < max(0.12, dt * 2.6) })
      else { continue }
      end = fitted
      let maxDrift = (i...end).map { abs(raw[$0].r / gain[$0] - first.r) }.max()!
      let later = unfiltered[end..<min(b, end + f(0.77))]
      guard maxDrift < max(18, first.r * 0.13),
        med(later.map { abs($0 - base) }) < max(1.1, amp * 0.24)
      else { continue }
      let artifact = unfiltered[i...end].map { ($0 - base) / amp }
      guard artifact.max()! < 1.36 else { continue }
      let variation = zip(artifact.dropFirst(), artifact).map { abs($0 - $1) }.reduce(0, +)
      var u = i
      let shape = model.x.map { v -> Double in
        while u < b - 1 && t[u] < t[i] + v * duration { u += 1 }
        return (unfiltered[u] - base) / amp
      }
      let confidence = model.score(shape)
      guard confidence > 0.33 else { continue }
      let drop = raw[i].g / gain[i] - first.g
      let red = raw[i].r / gain[i] - first.r
      let blue = raw[i].b / gain[i] - first.b
      let residual = abs(before - final) / amp
      let endResidual = med(later.map { abs($0 - base) }) / amp
      let precision = amp / (0.42 + noise + abs(before - final) * 0.5)
      let contactWeight = min(1.0, movement / 40) * min(1.0, displacement / 35)
      let balance = 1 + abs(red) / 10 + max(0, blue - drop) / 8 + abs(t[i] - t[edge]) * 3
      let tip = landmark(r)
      let tipFactor = (0.25 + tip.near) * (0.4 + tip.asymmetry)
      let strength =
        sqrt(amp * min(40, precision)) * confidence * sqrt(contactWeight) * tipFactor
        / (1 + endResidual + 0.05 * variation + 6 * loss) / balance
      for j in i..<b {
        y[j] = base + amp * exp(-2.302585093 * pow((t[j] - t[i]) / duration, power))
      }
      var onset = i - 1
      while onset > edge - w && raw[onset].delta(covered) > max(5, 0.23 * displacement) {
        onset -= 1
      }
      let features =
        [
          amp, noise, precision, residual, displacement, priorNoise, maxDrift,
          drop, red, blue, endResidual, variation, confidence, Double(i - edge) * dt,
          abs(white[i] - white[end]), abs(gain[i] - gain[end]), abs(t[i] - t[onset]),
          abs(first.r - last.r), abs(first.b - last.b), preNoise, tailNoise, bestEdge, movement,
          contactWeight, balance, loss, power, abs(t[observed] - t[end]), tip.near, tip.asymmetry,
          tip.surround,
        ] + shape
      let c = Candidate(
        trace: index, start: i, end: end, onset: onset, baseline: base, peak: maxLevel,
        strength: strength, score: confidence, smoothed: y)
      sites.append(Site(c: c, r: r, features: features))
    }
    return Detection(sites: sites, window: part, event: t[edge], mask: bestEdge, clip: clip)
  }
}

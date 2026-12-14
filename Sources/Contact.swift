import Foundation

private func chroma(_ pixel: RGB) -> Double {
  100 * log(max(1, pixel.g) / max(1, pixel.r))
}

struct Withdrawal: LocalizedError {
  let time: Double
  let rect: CGRect
  var detail: String? = nil
  var lightCheck: String? = nil
  var insufficientColor = false
  var nail: NailRoute? = nil
  var anatomyNote: String? = nil
  var errorDescription: String? {
    detail
      ?? "Se localizó una posible retirada, pero el color siguió cambiando. Falta una referencia estable para el T90."
  }
}

extension Engine {
  // Las celdas de control deben quedar fuera del posible punto de compresión.
  // Un cambio sincrónico en casi toda la toma sugiere un cambio de exposición.
  func fieldChanged(_ clip: Clip, _ m: Measurement) -> Bool {
    let x = m.area.rect.midX
    let y = m.area.rect.midY
    let far = clip.traces.filter { z in
      hypot((z.rect.midX - x) * max(1, clip.aspect), (z.rect.midY - y) * max(1, 1 / clip.aspect))
        > 0.24
    }
    guard far.count > 12 else { return true }
    let frame = m.c.start
    let last = m.c.end
    let k = max(1, Int((0.10 / clip.step).rounded()))
    let changes = far.compactMap { z -> Double? in
      let a = z.rgb[frame]
      let b = z.rgb[last]
      guard min(a.g, b.g, a.r, b.r) > 25, abs(a.r - b.r) < 25 else { return nil }
      return chroma(a) - chroma(b)
    }
    if changes.count > far.count / 4 && med(changes) >= max(1.25, 0.45 * m.c.amplitude) {
      return true
    }
    for i in stride(from: max(0, frame - k), to: last, by: k) {
      let j = min(last, i + k)
      let jumps = far.filter { abs($0.rgb[j].r - $0.rgb[i].r) > 16 }
      if jumps.count * 2 > far.count { return true }
    }
    return false
  }

  func contact(_ clip: Clip, point: CGPoint? = nil, morphology: Bool = true) throws -> Measurement {
    // Un corte de imagen invalidaría el reposo inicial. Aislar el plano
    // continuo de mayor duración, conservando los tiempos de presentación.
    guard clip.time.count > 32 else { throw Problem("Faltan fotogramas.") }
    var cuts = [0]
    for j in 1..<clip.time.count {
      let moved = clip.traces.filter { $0.rgb[j].delta($0.rgb[j - 1]) > 31 }.count
      if moved * 100 > clip.traces.count * 62 { cuts.append(j) }
    }
    if cuts.count > 1 {
      cuts.append(clip.time.count)
      let ranges = zip(cuts, cuts.dropFirst()).map { $0..<$1 }
      func duration(_ r: Range<Int>) -> Double {
        clip.time[r.upperBound - 1] - clip.time[r.lowerBound]
      }
      guard let range = ranges.max(by: { duration($0) < duration($1) }), duration(range) > 2.75
      else {
        throw Problem("Demasiados cortes. Graba una maniobra continua.")
      }
      let offset = range.lowerBound
      func subset(_ traces: [Trace]) -> [Trace] {
        traces.map { Trace(rect: $0.rect, rgb: Array($0.rgb[range])) }
      }
      let part = Clip(
        time: clip.time[range].map { $0 - clip.time[offset] }, traces: subset(clip.traces),
        aspect: clip.aspect, offset: clip.offset + clip.time[offset], fine: subset(clip.fine))
      let m: Measurement
      do { m = try measureShot(part, point: point, morphology: morphology) } catch let hint
        as Withdrawal
      { throw Withdrawal(time: hint.time + clip.time[offset], rect: hint.rect) }
      let c = m.c
      let whole = m.local ? clip.fine[c.trace] : clip.traces[c.trace]
      var curve = whole.rgb.map(chroma)
      curve.replaceSubrange(range, with: c.smoothed)
      let updated = Candidate(
        trace: c.trace, start: c.start + offset, end: c.end + offset, onset: c.onset + offset,
        baseline: c.baseline, peak: c.peak, strength: c.strength, score: c.score, smoothed: curve)
      return Measurement(
        c: updated, t: clip.time, area: whole, spread: m.spread, zones: m.zones, contact: true,
        local: m.local, shot: range)
    }
    return try measureShot(clip, point: point, morphology: morphology)
  }

  private func measureShot(_ clip: Clip, point: CGPoint?, morphology: Bool) throws -> Measurement {
    do {
      let first = try legacyContact(clip, point: point)
      if !fieldChanged(clip, first) { return first }
    } catch {
      if let next = try localContact(clip, point: point, morphology: morphology) { return next }
      throw error
    }
    throw Problem(
      "El color o el brillo cambian también fuera del punto de presión. Repite con exposición fija y luz uniforme."
    )
  }

  // Búsqueda local en tomas con movimiento al principio o al final.
  // La meseta posterior es una referencia óptica alternativa. No se extrapola
  // la porción que permanece oculta ni se infiere la fuerza del operador.
  func localContact(_ clip: Clip, point: CGPoint?, morphology: Bool) throws -> Measurement? {
    let t = clip.time
    let n = t.count
    let dt = clip.step
    guard dt > 0, dt < 0.085, t.last! > 2.75, !clip.fine.isEmpty else { return nil }
    func f(_ s: Double) -> Int { max(1, Int((s / dt).rounded())) }
    let span = f(0.52)
    let settle = f(0.14)
    let k = f(0.042)
    let follow = f(0.56)
    guard n > span * 6 + 4 else { return nil }
    // Un desplazamiento persistente del contorno del dedo invalida las celdas fijas.
    let edge = clip.traces.map { z -> (Bool, Bool) in
      let a = z.rgb.prefix(span).reduce(RGB(), +) / Double(span)
      let b = z.rgb.suffix(span).reduce(RGB(), +) / Double(span)
      return (a.r > a.b + 14 && b.r < b.b - 10, b.r > b.b + 14 && a.r < a.b - 10)
    }
    if min(edge.filter({ $0.0 }).count, edge.filter({ $0.1 }).count) * 20 > edge.count {
      return nil
    }

    var pool = [Candidate]()
    let seek = f(0.18)
    let minTail = f(1.16)
    let hold = f(0.18)
    for (index, z) in clip.fine.enumerated() {
      if index % 64 == 0 { try Task.checkCancellation() }
      let rect = z.rect
      if point == nil
        && (rect.midX < 0.12 || rect.midX > 0.88 || rect.midY < 0.12 || rect.midY > 0.88)
      {
        continue
      }
      if let point, !rect.insetBy(dx: -rect.width * 2.2, dy: -rect.height * 2.2).contains(point) {
        continue
      }
      let a = z.rgb
      let values = a.map(chroma)
      var y = values
      for i in k..<(n - k) { y[i] = values[(i - k)...(i + k)].reduce(0, +) / Double(2 * k + 1) }
      var best: Candidate?
      // Primera señal estable después de que el dedo se aparta. Se exige tejido
      // iluminado y un máximo local seguido de recuperación. Se excluye el borde del guante.
      for i in (span * 3)..<(n - minTail) {
        let afterEdge =
          a[i - 2 * k].delta(a[i]) > 19 && a[i].delta(a[i + 1]) < 12
          && values[i] > values[i + settle] + 1.4
        guard afterEdge || (y[i] >= y[i - 1] && y[i] > y[i + 1]), values[i] > -75, values[i] < -1.0,
          y[i] - y[i + span] > 1.12, a[i].r < 248, a[i].g > 32, a[i].r > a[i].b,
          a[i].delta(a[i + k]) < 9, afterEdge || abs(a[i].r - a[i - k].r) < 8,
          abs(a[i].r - a[i + settle].r) < 12
        else { continue }
        let pre = a[(i - span)..<(i - seek)].reduce(RGB(), +) / Double(span - seek)
        let motion = pre.delta(a[i])
        guard motion > 9, pre.g > 20, pre.r > 27,
          a[(i - span)..<(i - seek)].filter({ $0.delta(pre) < 18 }).count * 3 >= (span - seek) * 2
        else { continue }
        var onset = i - span
        while onset < i - 1 && a[onset].delta(pre) < max(6, motion * 0.26) { onset += 1 }
        guard t[i] - t[onset] <= 0.48 else { continue }
        // Descartar un pico producido por el propio movimiento o por un salto de edición.
        let through = min(n - 1, i + f(6.8))
        let peak = afterEdge ? values[i] : y[i]
        guard (i - seek...i + span).allSatisfy({ t[$0] - t[$0 - 1] < max(dt * 2.65, 0.112) }),
          (i + 1...i + span).allSatisfy({
            abs(a[$0].r - a[i].r) < 19 && a[$0].delta(a[$0 - 1]) < 13
          }),
          (i + k...i + seek).allSatisfy({ y[$0] <= peak + 0.5 })
        else { continue }
        // Elegir la primera meseta con dispersión y pendiente pequeñas, que se
        // sostenga después del cruce. Evitar el extremo truncado de una curva.
        for finish in stride(from: i + minTail, through: through, by: f(0.22)) {
          let tail = finish - follow
          let base = med(Array(y[tail...finish]))
          let amp = peak - base
          guard amp > 2.3, amp < 26, a[i].g - a[finish].g > 2,
            abs(a[i].r - a[finish].r) < max(15, 0.08 * a[i].r),
            med(y[tail...finish].map { abs($0 - base) }) < min(1.2, amp * 0.16),
            abs(med(Array(y[tail..<tail + settle])) - med(Array(y[finish - settle...finish])))
              < max(0.7, amp * 0.16)
          else { continue }
          // El color que sigue descendiendo después de la supuesta meseta
          // delata una recuperación aún incompleta. No usar un final artificial.
          let extensionEnd = min(through, finish + f(1.25))
          let later = y[finish...extensionEnd]
          let falling =
            later.count > settle
            && med(Array(later.suffix(min(later.count, span)))) < base - max(0.85, 0.09 * amp)
          let target = base + amp * 0.1
          guard
            let end = (i + 1...tail + settle).first(where: { j in
              y[j] <= target
                && y[j..<(j + hold)].filter({ $0 < target + amp * 0.055 }).count * 5 >= hold * 4
            })
          else { continue }
          let elapsed = t[end] - t[i]
          guard elapsed >= 0.24, t[finish] - t[end] >= 0.38,
            (i + 1...finish).allSatisfy({
              t[$0] - t[$0 - 1] < max(dt * 2.65, 0.112)
                && abs(a[$0].r - a[i].r) < 20 && a[$0].delta(a[$0 - 1]) < 14
            }),
            y[end...finish].filter({ abs($0 - base) < max(1.35, 0.24 * amp) }).count * 5
              >= (finish - end) * 4
          else { continue }
          var j = i
          let features = model.x.map { pos -> Double in
            while j < n - 1 && t[j] < t[i] + pos * elapsed { j += 1 }
            return (y[j] - base) / amp
          }
          let score = model.score(features)
          guard !morphology || score > 0.58,
            features.prefix(8).allSatisfy({ $0 > -0.12 && $0 < 1.27 })
          else { continue }
          let weight = min(amp, 9) * sqrt(min(motion, 36)) * (morphology ? score : 1)
          if weight > best?.strength ?? 0 {
            var curve = y
            curve[i] = peak
            best = Candidate(
              trace: index, start: i, end: end, onset: onset, baseline: base, peak: peak,
              strength: weight, score: score, smoothed: curve, unstable: falling)
          }
          break
        }
      }
      if let best { pool.append(best) }
    }
    var chosen: Measurement?
    var maximum = 0.0
    for c in pool {
      let zone = clip.fine[c.trace]
      let neighbors = pool.filter { p in
        let r = clip.fine[p.trace].rect
        return abs(t[p.start] - t[c.start]) <= 0.20
          && hypot((r.midX - zone.rect.midX) / r.width, (r.midY - zone.rect.midY) / r.height) < 2.35
          && p.strength > 0.20 * c.strength
      }
      guard neighbors.count >= 3 else { continue }
      let intervals = neighbors.map { t[$0.end] - t[$0.start] }
      let middle = med(intervals)
      let spread = med(intervals.map { abs($0 - middle) })
      let difference = abs(t[c.end] - t[c.start] - middle)
      guard spread < max(0.16, 0.22 * middle), difference < max(0.14, 0.25 * middle) else {
        continue
      }
      let support = neighbors.reduce(0.0) { $0 + $1.strength }
      let ring = clip.fine.filter { z in
        let r = z.rect
        return abs(r.midX - zone.rect.midX) < 1.6 * r.width
          && abs(r.midY - zone.rect.midY) < 1.6 * r.height
      }
      guard ring.count == 9 else { continue }
      let i = c.start
      let j = c.end
      let variation = [i, (i + j) / 2, j].map { u -> Double in
        let avg = ring.map({ $0.rgb[u] }).reduce(RGB(), +) / Double(ring.count)
        return sqrt(ring.map({ pow($0.rgb[u].delta(avg), 2) }).reduce(0, +) / Double(ring.count))
      }.max()!
      let surround = clip.fine.filter { z in
        let r = z.rect
        return hypot((r.midX - zone.rect.midX) / r.width, (r.midY - zone.rect.midY) / r.height)
          < 5.6
      }
      let before = i - span
      let motion = surround.map { z in z.rgb[i].delta(z.rgb[before]) }.sorted()
      let amplitude = motion[Int(Double(motion.count) * 0.85)]
      guard variation < 24, amplitude >= 20 else { continue }
      // La señal puede corresponder al propio operador. Buscar la transición
      // dominante en la vecindad sin usar la curva temporal del candidato.
      let width = f(0.10)
      let steps = Array(stride(from: i - span, through: i + settle, by: max(1, k)))
      let energy = steps.map { u -> Double in
        let motion = surround.map { z in min(70, z.rgb[u].delta(z.rgb[u + width])) }
        return motion.reduce(0, +) / Double(surround.count)
      }
      let sharp = energy.max()!
      let moment = steps[energy.firstIndex(of: sharp)!] + width
      let delay = t[i] - t[moment]
      let areaFlow = ring.map { z in min(48, z.rgb[i].delta(z.rgb[before])) }.reduce(0, +) / 9
      let prior =
        surround.map { z in min(70, z.rgb[before].delta(z.rgb[before - span])) }.reduce(0, +)
        / Double(surround.count)
      let post =
        surround.map { z in min(70, z.rgb[i].delta(z.rgb[i + span])) }.reduce(0, +)
        / Double(surround.count)
      // Frente al movimiento difuso se exige una transición local más intensa
      // que la deriva previa y posterior de la misma región.
      guard areaFlow >= max(18, prior * 1.25, post * 1.1), sharp >= 8, delay >= -0.08 else {
        continue
      }
      let rank =
        ((support / Double(neighbors.count)) * sqrt(min(9, Double(neighbors.count))) + c.strength
          * 2.5) / (1 + spread + difference) / (1 + variation / 15)
        * pow(min(1, areaFlow / 30), 2) * min(1, sharp / 22) / (1 + 5 * abs(delay))
      if rank > maximum {
        let m = Measurement(
          c: c, t: t, area: zone, spread: spread, zones: neighbors.count, contact: true, local: true
        )
        if !fieldChanged(clip, m) {
          maximum = rank
          chosen = m
        }
      }
    }
    if let m = chosen {
      let nearby = pool.filter { p in
        let r = clip.fine[p.trace].rect
        return abs(t[p.start] - m.release) <= 0.20
          && hypot((r.midX - m.area.rect.midX) / r.width, (r.midY - m.area.rect.midY) / r.height)
            < 2.35
          && p.strength > 0.20 * m.c.strength
      }
      if m.c.unstable || nearby.filter({ !$0.unstable }).count < 3 {
        throw Withdrawal(time: m.release, rect: m.area.rect)
      }
    }
    return chosen
  }
}

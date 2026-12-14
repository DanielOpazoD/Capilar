import Foundation

// Evalúa dos fallos físicos que pueden imitar una recuperación. Las pruebas
// son independientes de la forma de la curva verde/rojo.
struct MultipleEvents: LocalizedError {
  var errorDescription: String? { "Se detectaron varias retiradas. Recorta una sola maniobra." }
}

struct Geometry {
  let cols: Int, rows: Int
  let pre, post: [RGB]
  let sharpness: Double
  let overlap: Double
  let darkening: Double
  let comparison: Bool

  init(_ clip: Clip) {
    let c = Int((1 / clip.fine[0].rect.width).rounded())
    let r = Int((1 / clip.fine[0].rect.height).rounded())
    cols = c
    rows = r
    var initial = Array(repeating: RGB(), count: c * r)
    var final = initial
    let span = min(clip.time.count / 4, max(2, Int(0.34 / clip.step)))
    let skip = min(clip.time.count / 8, max(1, Int(0.14 / clip.step)))
    for z in clip.fine {
      let x = min(c - 1, max(0, Int(z.rect.midX * Double(c))))
      let y = min(r - 1, max(0, Int(z.rect.midY * Double(r))))
      initial[y * c + x] = z.rgb[skip..<(skip + span)].reduce(RGB(), +) / Double(span)
      final[y * c + x] = z.rgb.dropLast(skip).suffix(span).reduce(RGB(), +) / Double(span)
    }
    pre = initial
    post = final
    func gradient(_ a: [RGB]) -> Double {
      var sum = 0.0
      for j in 1..<r - 1 {
        for i in 1..<c - 1 {
          let l = j * c + i
          sum += abs(4 * a[l].r - a[l - 1].r - a[l + 1].r - a[l - c].r - a[l + c].r)
        }
      }
      return sum / Double((r - 2) * (c - 2))
    }
    sharpness = gradient(final) / max(0.1, gradient(initial))
    var left = 0
    var right = 0
    var intersection = 0
    var darker = 0
    func red(_ a: RGB) -> Bool { a.r > a.g * 1.12 && a.r > a.b * 1.07 && a.g > 20 }
    for m in initial.indices {
      let a = red(initial[m])
      let b = red(final[m])
      if a { left += 1 }
      if b { right += 1 }
      if a && b {
        intersection += 1
        if final[m].r < 0.80 * initial[m].r { darker += 1 }
      }
    }
    darkening = Double(darker) / Double(max(1, intersection))
    comparison = min(left, right) * 20 > c * r
    overlap = Double(intersection) / Double(max(1, left + right - intersection))
  }

  func check() throws {
    if comparison && overlap < 0.50 {
      throw Problem(
        "La silueta de la mano cambia demasiado. No se pudo confirmar que sigue siendo el mismo tejido."
      )
    }
    if comparison && darkening > 0.20 {
      throw Problem(
        "Una parte extensa de la mano perdió brillo. Verifica la luz y que el dedo no haya cambiado de posición."
      )
    }
    if comparison && sharpness < 0.53 {
      throw Problem(
        "La imagen pierde nitidez después de la presión. Comprueba el enfoque del teléfono.")
    }
  }

  // Inspección de color y contorno sobre celdas adyacentes a la zona hallada.
  // Solo se veta el desplazamiento si una segunda posición explica mucho mejor la textura.
  func displacement(_ point: CGPoint) -> (Double, Double) {
    let short = min(cols, rows)
    let x = Int(point.x * Double(cols))
    let y = Int(point.y * Double(rows))
    let radius = Int((Double(short) * 0.16).rounded())
    let margin = Int((Double(short) * 0.24).rounded())
    guard x >= radius, y >= radius, x + radius < cols, y + radius < rows else { return (0, 0) }
    func mismatch(_ dx: Int, _ dy: Int) -> Double {
      var score = 0.0
      for v in y - radius...y + radius {
        for u in x - radius...x + radius {
          let a = pre[v * cols + u]
          let b = post[(v + dy) * cols + u + dx]
          score += min(48, a.delta(b))
        }
      }
      return score / Double((2 * radius + 1) * (2 * radius + 1))
    }
    let same = mismatch(0, 0)
    if same < 7 { return (0, 0) }
    var distance = 0.0
    var best = same
    for dy in -margin...margin where y + dy >= radius && y + dy + radius < rows {
      for dx in -margin...margin where x + dx >= radius && x + dx + radius < cols {
        let cost = mismatch(dx, dy)
        if cost < best {
          best = cost
          distance = hypot(Double(dx), Double(dy)) / Double(short)
        }
      }
    }
    return (distance, 1 - best / same)
  }
  func verifyOptics(_ m: Measurement, path: Walk, clip: Clip) throws {
    guard let route = m.path, let interval = m.shot else {
      throw Problem("Trayectoria incompleta.")
    }
    let quality = route.quality.sorted()
    guard route.pixels < path.resolution * 0.155,
      quality[quality.count / 10] >= 0.80
    else {
      throw Problem("El tejido se desplazó demasiado o cambió la textura de referencia.")
    }
    let a = m.area.rgb
    let tail = interval.suffix(max(2, Int(0.35 / clip.step)))
    let first = interval.filter { $0 >= m.c.start }.prefix(max(1, Int(0.07 / clip.step)))
    let head = first.map { a[$0] }.reduce(RGB(), +) / Double(first.count)
    let base = tail.map { a[$0] }.reduce(RGB(), +) / Double(tail.count)
    let dr = head.r - base.r
    let dg = head.g - base.g
    let db = head.b - base.b
    let change = dg - dr
    // Un reflejo blanco afecta los tres canales. El cociente G/R puede
    // variar sin un cambio diferencial suficiente en G menos R.
    guard change > max(1.3, 0.18 * max(abs(dr), abs(dg), abs(db))) else {
      throw Problem("El brillo cambió sin una recuperación de color diferenciable.")
    }
    if comparison {
      let r = route.boxes[0]
      let last = route.boxes.last!
      let scale = Double(min(rows, cols))
      let x = r.midX * Double(cols)
      let y = r.midY * Double(rows)
      let neighbors = pre.indices.filter { j in
        let dx = Double(j % cols) + 0.5 - x
        let dy = Double(j / cols) + 0.5 - y
        return hypot(dx, dy) < 0.068 * scale
      }
      guard neighbors.count > 1 else { throw Problem("El punto está demasiado cerca del borde.") }
      let expected = med(neighbors.map { pre[$0].r })
      let reference = med(neighbors.map { 100 * log(max(1, pre[$0].g) / max(1, pre[$0].r)) })
      let plateau = 100 * log(max(1, base.g) / max(1, base.r))
      guard abs(expected - base.r) < max(24, 0.18 * expected), abs(reference - plateau) < 12,
        min(last.midX, 1 - last.midX, last.midY, 1 - last.midY) > 0.085
      else {
        throw Problem("El color final no permite identificar el tejido que se veía en reposo.")
      }
    }
  }
  func confirm(_ point: CGPoint, fixed: Bool) throws {
    if comparison {
      let (offset, improvement) = displacement(point)
      guard offset < (fixed ? 0.091 : 0.145) || improvement < 0.44 else {
        throw Problem(
          "Se detectó un desplazamiento amplio de la zona comprimida. La señal de color puede proceder de otra superficie."
        )
      }
    }
  }
}

struct MotionEngine {
  let engine: Engine
  let quality: Forest
  var locator: Forest? = nil
  var calibration: Forest? = nil
  var bareModel: Forest? = nil
  var glare: GlareGate? = nil
  var strictMode = true
  var spatial: SpatialFilter? = nil
  var corroborate = false
  // Aplicar el control aunque no se haya podido estimar el instante del movimiento.
  private func checked(_ value: Measurement, in clip: Clip) throws -> Measurement {
    let m = try validated(value, in: clip)
    if let spatial {
      guard let glare else { throw Problem("Falta el filtro de reflejos.") }
      return try spatial.review(m, OpticalReview(m, clip), gate: glare)
    }
    guard let glare else { return m }
    return try glare.review(m, OpticalReview(m, clip), strictMode: strictMode, corroborate: corroborate)
  }

  // Una sola decisión sobre la medición definitiva. Un veto nunca
  // dispara otra búsqueda de una curva que parezca más favorable.
  private func validated(_ m: Measurement, in clip: Clip) throws -> Measurement {
    guard let model = calibration else { return m }
    let r = OpticalReview(m, clip)
    try Task.checkCancellation()
    if r.remoteChange() > 3 {
      throw Withdrawal(
        time: m.release, rect: m.area.rect,
        detail:
          "El cambio de color también aparece lejos del punto. Revisa la luz y el balance de blancos."
      )
    }
    if r.redRatio() < 0.80 {
      throw Withdrawal(
        time: m.release, rect: m.area.rect,
        detail: "El tejido termina mucho más oscuro. Comprueba la posición del dedo y las sombras.")
    }
    if r.anotherRelease() > 0.52 { throw MultipleEvents() }
    guard let duration = m.fromMovement, m.seconds >= 0.55,
      m.reference != "meseta_temprana_verificada"
    else { return m }
    let f = try r.features()
    guard f.count == 87, f.allSatisfy({ $0.isFinite }), model.x.count == f.count,
      !model.trees.isEmpty
    else { return m }
    let fraction = min(0.22, max(-0.22, model.score(f)))
    let correction = min(0.45, max(-0.45, fraction * m.seconds))
    guard m.end + correction <= clip.time[r.last - 1] - 0.15 else { return m }
    var result = m
    result.calibrated = duration + correction
    // Perfil experimental para presión con el propio dedo sin guante.
    // Se conserva la medición original y el ajuste mixto en el CSV.
    if let bareModel, bareModel.x.count == f.count, !bareModel.trees.isEmpty {
      let delta = min(0.45, max(-0.45, min(0.22, max(-0.22, bareModel.score(f))) * m.seconds))
      if m.end + delta <= clip.time[r.last - 1] - 0.15 { result.bare = duration + delta }
    }
    return result
  }

  // Último filtro independiente de la forma del ajuste. Una vez elegida la
  // curva, un fallo cancela el resultado en lugar de buscar otra cifra.
  // Detectar una segunda aparición sostenida de la misma oclusión, incluso
  // cuando el movimiento global de una de las maniobras fue pequeño.
  func repeated(_ m: Measurement, clip: Clip) -> Bool {
    let t = clip.time
    let dt = clip.step
    guard m.contact, t.last! > 5, dt > 0 else { return false }
    let r = m.area.rect
    let center = clip.fine.filter { z in
      hypot(
        (z.rect.midX - r.midX) * max(1, clip.aspect),
        (z.rect.midY - r.midY) * max(1, 1 / clip.aspect)) < 0.070
    }
    let step = max(1, Int((0.12 / dt).rounded()))
    let stop = m.c.start - 3 * step
    let start = stop - 4 * step
    guard center.count >= 5, start > 0, t.count > 14 * step else { return false }
    let times = Array(stride(from: 0, to: t.count, by: step))
    var close = [Int](repeating: 0, count: times.count)
    var seen = 0
    for z in center {
      let cover = z.rgb[start..<stop].reduce(RGB(), +) / Double(stop - start)
      let base = z.rgb.suffix(4 * step).reduce(RGB(), +) / Double(4 * step)
      let difference = base.delta(cover)
      if difference < 22 { continue }
      seen += 1
      for (i, j) in times.enumerated() where z.rgb[j].delta(cover) < 0.40 * difference {
        close[i] += 1
      }
    }
    guard seen * 2 >= center.count else { return false }
    var pressed = 0
    var gap = 0
    var cycles = 0
    var down = false
    for n in close {
      if n * 3 >= seen * 2 {
        pressed += 1
        gap = 0
        if !down && pressed >= 5 {
          cycles += 1
          down = true
        }
      } else {
        pressed = 0
        gap += 1
        if gap >= 7 { down = false }
      }
    }
    return cycles >= 2
  }

  private func inspect(_ m: Measurement, in clip: Clip) throws -> Measurement {
    if repeated(m, clip: clip) { throw MultipleEvents() }
    func reject(_ reason: String) -> Withdrawal {
      Withdrawal(time: m.release, rect: m.area.rect, detail: reason)
    }
    let a = m.area.rgb
    let ratio = clip.aspect
    let boxes = m.path?.boxes ?? [m.area.rect]
    for box in boxes {
      let margin = min(
        min(box.midX, 1 - box.midX) * max(1, ratio), min(box.midY, 1 - box.midY) * max(1, 1 / ratio)
      )
      guard margin >= 0.15 else {
        throw reject(
          "El recuadro queda muy cerca del borde. Encuadra el dedo completo y deja espacio a ambos lados."
        )
      }
    }
    let end = (m.shot?.upperBound ?? a.count)
    let initial = m.c.start..<min(end, m.c.start + max(2, Int((0.085 / clip.step).rounded())))
    let final = max(m.c.end, end - max(3, Int((0.35 / clip.step).rounded())))..<end
    guard initial.upperBound <= final.lowerBound, final.count >= 2 else {
      throw reject("La referencia final es demasiado breve.")
    }
    func medianRGB(_ values: [RGB], _ range: Range<Int>) -> RGB {
      let v = values[range]
      return RGB(r: med(v.map { $0.r }), g: med(v.map { $0.g }), b: med(v.map { $0.b }))
    }
    let first = medianRGB(a, initial)
    let last = medianRGB(a, final)
    var gains = [Double]()
    for tr in clip.traces {
      let x = (tr.rect.midX - m.area.rect.midX) * max(1, ratio)
      let y = (tr.rect.midY - m.area.rect.midY) * max(1, 1 / ratio)
      if hypot(x, y) < 0.24 { continue }
      let r0 = med(tr.rgb[initial].map { $0.r })
      let r1 = med(tr.rgb[final].map { $0.r })
      if r0 > 24 && r1 > 24 && max(r0, r1) < 244 && abs(r0 - r1) < 25 { gains.append(r0 / r1) }
    }
    let gain = gains.count >= 12 ? med(gains) : 1
    let dr = first.r / gain - last.r
    let dg = first.g / gain - last.g
    // Convención conservadora del prototipo. La cámara puede confundir
    // una luz de color localizada con la recuperación óptica del tejido.
    guard dg > 0 && dg - dr > max(1.3, dg * 0.50) else {
      throw reject(
        "El cambio de color no se distingue bien de un cambio de brillo. Evita reflejos y fija la iluminación."
      )
    }
    var output = m
    output.movementIndex = m.detectMovement(in: clip)
    return output
  }

  func estimate(_ clip: Clip, url: URL, point: CGPoint? = nil) throws -> Measurement {
    try finish(candidate(clip, url: url, point: point), in: clip)
  }

  func finish(_ m: Measurement, in clip: Clip) throws -> Measurement {
    try checked(inspect(m, in: clip), in: clip)
  }

  func followed(_ clip: Clip, url: URL, point: CGPoint, at t: Double) throws -> Measurement {
    do { _ = try engine.detect(clip.sensor?.clip(clip) ?? clip) } catch is MultipleEvents {
      throw MultipleEvents()
    } catch is CancellationError { throw CancellationError() } catch
    { /* La ayuda aporta el inicio y el punto aunque falle el detector. */  }
    return try checked(inspect(tracked(clip, url: url, point: point, at: t), in: clip), in: clip)
  }

  private func tracked(_ clip: Clip, url: URL, point: CGPoint, at t: Double) throws -> Measurement {
    if let grid = clip.sensor {
      return try grid.convert {
        try tracked(
          grid.clip(clip), url: url, point: point.applying(grid.display.inverted()), at: t)
      }
    }
    let index = clip.time.indices.min { abs(clip.time[$0] - t) < abs(clip.time[$1] - t) }!
    guard t > 1.0, clip.step < 0.085, clip.time.last! - t > 1.25 else {
      throw Problem("Faltan imágenes útiles de la retirada.")
    }
    let geometry = Geometry(clip)
    try geometry.check()
    try geometry.confirm(point, fixed: false)
    let film = try Footage.decode(url, clip, from: index)
    func result(_ path: Walk) throws -> Measurement {
      let measured = try engine.tracking(clip, walk: path)
      if engine.fieldChanged(clip, measured) {
        throw Problem("El color o la exposición cambiaron también lejos del sitio de presión.")
      }
      try geometry.verifyOptics(measured, path: path, clip: clip)
      return measured
    }
    // Cinco inicios cercanos reducen la dependencia de la fase de muestreo.
    // Se exige mayoría absoluta y se conserva una curva medida, no el promedio.
    func sample(_ p: CGPoint) throws -> Walk {
      let initial = try Walk.trace(film, at: p)
      if initial.length > max(18, Int(1.22 / clip.step)) { return initial }
      let later = max(1, Int((0.13 / clip.step).rounded()))
      return try Walk.trace(film, at: p, offset: later)
    }
    // Un movimiento varios segundos después del retorno puede alterar la
    // referencia. Comprobar el retorno rápido en dos ventanas predefinidas.
    func early(_ path: Walk) throws -> Measurement {
      let times = clip.time
      let offset = times[path.start]
      guard path.length > 20, times[path.start + path.length - 1] - offset >= 2.55 else {
        throw Problem("Falta seguimiento para contrastar dos mesetas.")
      }
      func window(_ seconds: Double) throws -> Measurement {
        let count = times[path.start..<(path.start + path.length)].prefix { $0 - offset < seconds }
          .count
        let m = try result(path.prefix(count))
        guard m.zones >= 5, m.seconds <= 0.80, m.spread <= 0.115, m.c.amplitude >= 4,
          m.end - offset < 1.0
        else { throw Problem("El retorno inicial no es uniforme.") }
        return try inspect(m, in: clip)
      }
      var a = try window(1.85)
      let b = try window(2.40)
      let distance = hypot(
        (a.area.rect.midX - b.area.rect.midX) * max(1, clip.aspect),
        (a.area.rect.midY - b.area.rect.midY) * max(1, 1 / clip.aspect))
      guard abs(a.seconds - b.seconds) <= max(0.115, clip.step * 2),
        abs(a.release - b.release) <= 0.105, distance <= 0.065,
        let trajectory = a.path, let interval = a.shot
      else {
        throw Problem("La duración cambia con la referencia.")
      }
      // Contrastar el MISMO tejido en el resto de la trayectoria.
      guard
        let k = path.rects.firstIndex(where: {
          abs($0.midX + path.points[0].x - trajectory.boxes[0].midX) < 0.0001
            && abs($0.midY + path.points[0].y - trajectory.boxes[0].midY) < 0.0001
        })
      else { throw Problem("Sin correspondencia espacial.") }
      let future = (interval.upperBound - path.start)..<path.length
      let later = future.map { j -> Double in
        let p = path.tracks[k][j]
        return 100 * log(max(1, p.g) / max(1, p.r)) - a.c.baseline
      }
      guard abs(med(later)) < 0.28 * a.c.amplitude,
        med(later.map { abs($0) }) < 0.34 * a.c.amplitude
      else {
        throw Problem("La señal sigue cambiando después de la primera meseta.")
      }
      a.path = Trajectory(
        boxes: trajectory.boxes, quality: trajectory.quality,
        reference: "meseta_temprana_verificada", pixels: trajectory.pixels)
      return a
    }
    let shift = max(1, (Double(min(film.w, film.h)) * 0.007).rounded())
    let dx = shift / Double(film.w)
    let dy = shift / Double(film.h)
    var paths = [Walk]()
    var votes = [Measurement]()
    var reason: Error = Problem("No hubo una trayectoria estable.")
    for (x, y) in [(0.0, 0.0), (dx, 0.0), (-dx, 0.0), (0.0, dy), (0.0, -dy)] {
      try Task.checkCancellation()
      do {
        let path = try sample(CGPoint(x: point.x + x, y: point.y + y))
        paths.append(path)
        let m = try result(path)
        votes.append(m)
      } catch is CancellationError { throw CancellationError() } catch { reason = error }
    }
    func consensus(_ votes: [Measurement], minimum: Int) throws -> Measurement {
      guard !votes.isEmpty else { throw reason }
      let duration = med(votes.map { $0.seconds })
      let beginning = med(votes.map { $0.release })
      let midx = med(votes.map { $0.area.rect.midX })
      let midy = med(votes.map { $0.area.rect.midY })
      let stable = votes.filter { m in
        let d = hypot(
          (m.area.rect.midX - midx) * max(1, clip.aspect),
          (m.area.rect.midY - midy) * max(1, 1 / clip.aspect))
        return d <= 0.075 && abs(m.release - beginning) <= 0.14
          && abs(m.seconds - duration) <= max(0.18, 0.16 * duration)
      }
      guard stable.count >= minimum else {
        throw Problem("El tiempo o el lugar varían al mover un poco el recuadro. Revisa la toma.")
      }
      func cost(_ m: Measurement) -> Double {
        abs(m.seconds - duration) + 0.5 * abs(m.release - beginning) + 0.25 * m.spread
      }
      return stable.min { cost($0) < cost($1) }!
    }
    do { return try consensus(votes, minimum: 3) } catch {
      let initial = error
      guard paths.count >= 4, votes.allSatisfy({ $0.seconds < 1.0 }) else { throw initial }
      var fast = [Measurement]()
      for path in paths {
        try Task.checkCancellation()
        if let m = try? early(path) { fast.append(m) }
      }
      guard let m = try? consensus(fast, minimum: 3) else { throw initial }
      return m
    }

  }

  func candidate(_ clip: Clip, url: URL, point: CGPoint? = nil) throws -> Measurement {
    if let grid = clip.sensor {
      return try grid.convert {
        try candidate(grid.clip(clip), url: url, point: point?.applying(grid.display.inverted()))
      }
    }
    guard !clip.fine.isEmpty, clip.step < 0.085 else {
      throw Problem("Usa una toma de al menos 12 fps.")
    }
    let geometry = Geometry(clip)
    try geometry.check()
    var reason: Error = Problem("No se verificó una maniobra estable.")
    var map: Withdrawal?
    var continuous = false
    do {
      let detection = try engine.detect(clip, point: point)
      continuous = true
      if let locator, point == nil {
        map = try Footprint(event: detection.event, window: detection.window, clip: clip).locate(
          locator)
      }
      let fixed = try detection.estimate(quality: quality)
      let r = fixed.area.rect
      try geometry.confirm(CGPoint(x: r.midX, y: r.midY), fixed: true)
      // Una señal extensa y muy uniforme puede tener el máximo de la huella
      // fuera de la celda que representa la curva. Acotar la discrepancia y
      // exigir concordancia temporal entre ambos métodos antes de aceptarla.
      let broad = fixed.zones >= 12 && fixed.spread <= 0.10
      if let mark = map,
        hypot(
          (mark.rect.midX - r.midX) * max(1, clip.aspect),
          (mark.rect.midY - r.midY) * max(1, 1 / clip.aspect))
          > (broad && abs(fixed.release - mark.time) <= 0.12 ? 0.20 : 0.135)
      {
        throw Problem("La curva apareció lejos de la presión.")
      }
      return fixed
    } catch is MultipleEvents { throw MultipleEvents() } catch is CancellationError {
      throw CancellationError()
    } catch { reason = error }
    try Task.checkCancellation()
    var fallback: Withdrawal?
    do {
      if let m = try engine.localContact(clip, point: point, morphology: true) {
        fallback = Withdrawal(time: m.release, rect: m.area.rect)
      }
    } catch let edge as Withdrawal { fallback = edge }
    // Si el centro permanece visible, la retirada puede ocurrir a su lado.
    // Nunca usar la vía lateral ante dos maniobras o en una selección asistida.
    var lateral: Withdrawal?
    if point == nil && !continuous { lateral = try engine.lateral(clip) }
    func delta(_ a: Withdrawal, _ b: Withdrawal) -> Double {
      hypot(
        (a.rect.midX - b.rect.midX) * max(1, clip.aspect),
        (a.rect.midY - b.rect.midY) * max(1, 1 / clip.aspect))
    }
    func follow(_ hint: Withdrawal, side: Bool = false) throws -> Measurement {
      let start = CGPoint(x: hint.rect.midX, y: hint.rect.midY)
      let reading = try tracked(clip, url: url, point: start, at: hint.time)
      if side && (reading.seconds > 0.85 || reading.spread > 0.15 || reading.zones < 5) {
        throw Problem("La recuperación lateral carece de acuerdo entre zonas.")
      }
      return reading
    }
    if let hint = fallback {
      let near = map.map { delta($0, hint) <= 0.135 && hint.time - $0.time <= 0.20 } ?? true
      if near {
        do { return try follow(hint) } catch is CancellationError {
          throw CancellationError()
        } catch { reason = error }
      }
    }
    if let hint = map ?? lateral {
      do {
        let measured = try follow(hint, side: map == nil)
        guard abs(measured.release - hint.time) <= 0.16 else {
          throw Problem("La retirada y el primer cuadro estable están demasiado separados.")
        }
        return measured
      } catch is CancellationError { throw CancellationError() } catch {
        throw Withdrawal(time: hint.time, rect: hint.rect, detail: error.localizedDescription)
      }
    }
    if let h = fallback {
      throw Withdrawal(time: h.time, rect: h.rect, detail: reason.localizedDescription)
    }
    throw reason
  }
}

// Localizador de la huella. La duración y la coordenada absoluta no son predictores.
struct Footprint {
  let event: Double
  let window: Range<Int>
  let clip: Clip

  func grid() throws -> [(Int, [Double])] {
    let t = clip.time
    let traces = clip.fine
    let n = traces.count
    let unit = 1.0 / clip.step
    guard let zero = t.firstIndex(where: { $0 >= event - 0.001 }), n > 0 else { return [] }
    let width = Int((1 / traces[0].rect.width).rounded())
    let height = Int((1 / traces[0].rect.height).rounded())
    guard width * height == n else { return [] }
    let side = Double(min(width, height))
    func samples(_ left: Double, _ right: Double) -> Range<Int> {
      let i = max(window.lowerBound, zero + Int((unit * left).rounded()))
      return i..<max(i, min(window.upperBound, zero + Int((unit * right).rounded())))
    }
    let press = samples(-0.79, -0.36)
    let prev = window.prefix(max(2, Int(0.46 * unit)))
    let post = window.suffix(max(2, Int(0.46 * unit)))
    let examine = samples(-0.30, 0.39)
    let follow = samples(0.39, 0.65)
    let k = max(1, Int((0.072 * unit).rounded()))
    guard press.count >= 3, follow.count >= 3, examine.count > 2 * k,
      examine.lowerBound >= k, examine.upperBound + k < window.upperBound
    else { return [] }
    func signal(_ p: RGB) -> Double { 100 * log(max(1, p.g) / max(1, p.r)) }
    var data = [[Double]]()
    for z in traces {
      func color(_ a: Range<Int>) -> RGB { z.rgb[a].reduce(RGB(), +) / Double(a.count) }
      let base = color(prev)
      let end = color(post)
      let op = color(press)
      let drift = base.delta(end)
      let change = op.delta(base)
      let stable = color(follow)
      let motion = examine.map { j in z.rgb[j - k].delta(z.rgb[j + k]) }
      let peak = motion.max() ?? 0
      let j = examine.lowerBound + (motion.firstIndex(of: peak) ?? 0)
      let exposed = color(j + k..<min(window.upperBound, j + 2 * k + 1))
      let recovered = signal(exposed) - 0.5 * (signal(base) + signal(end))
      let shade = exposed.g - end.g - (exposed.r - end.r)
      let distance = min(1, max(0, (change - 7) / 26))
      let white = min(1, max(0, (recovered - 0.6) / 6))
      let move = min(1, max(0, (peak - 5) / 24))
      let pulse = min(1, max(0, (signal(stable) - signal(end) - 0.6) / 5))
      data.append([
        distance, white, move, pulse, change, drift, abs(op.r - base.r), abs(op.g - base.g),
        abs(op.b - base.b), abs(signal(op) - signal(end)), abs(signal(base) - signal(end)),
        peak, t[j] - event, recovered, shade, abs(exposed.r - base.r), signal(stable) - signal(end),
        abs(stable.r - end.r), op.r - op.g, base.r - base.g, base.g - base.b,
        abs(exposed.b - end.b),
      ])
    }
    var offsets = [(Int, Int, Int, Double, Double)]()
    let span = Int(ceil(side * 0.27))
    for v in -span...span {
      for u in -span...span {
        let r = hypot(Double(u), Double(v))
        if r > 0 && r <= 0.27 * side {
          let ring = r <= side * 0.060 ? 0 : (r <= side * 0.137 ? 1 : 2)
          offsets.append((u, v, ring, Double(u) / r, Double(v) / r))
        }
      }
    }
    var output = [(Int, [Double])]()
    for i in 0..<n {
      if i % 64 == 0 { try Task.checkCancellation() }
      let x = i % width
      let y = i / width
      let d = data[i]
      guard d[4] > 6, d[11] > 6, d[5] < 48, d[19] > 1, d[20] > -20,
        Double(min(x, y, width - x - 1, height - y - 1)) >= side * 0.10
      else { continue }
      var count = [0.0, 0, 0]
      var sums = [Double](repeating: 0, count: 36)
      for (dx, dy, ring, ux, uy) in offsets {
        if x + dx < 0 || x + dx >= width || y + dy < 0 || y + dy >= height { continue }
        let other = data[i + dy * width + dx]
        count[ring] += 1
        for f in 0..<4 {
          let l = ring * 12 + f * 3
          let w = other[f]
          sums[l] += w
          sums[l + 1] += w * ux
          sums[l + 2] += w * uy
        }
      }
      var features = d
      for f in 0..<12 {
        let l = f * 3
        features.append(sums[l] / max(1, count[f / 4]))
        features.append(hypot(sums[l + 1], sums[l + 2]) / max(1, sums[l]))
      }
      output.append((i, features))
    }
    return output
  }
}

extension Engine {
  // En una compresión lateral, el centro puede verse todo el tiempo. Buscar
  // una fase pálida continua, una retirada al lado y una caída cromática local.
  func lateral(_ clip: Clip) throws -> Withdrawal? {
    let t = clip.time
    let a = clip.fine
    let step = clip.step
    func frames(_ s: Double) -> Int { max(1, Int((s / step).rounded())) }
    let w = frames(0.12)
    let before = frames(0.42)
    let after = frames(0.56)
    let tail = frames(1.0)
    guard t.count > frames(4.1) else { return nil }
    let cols = Int((1 / a[0].rect.width).rounded())
    let rows = Int((1 / a[0].rect.height).rounded())
    guard cols * rows == a.count else { return nil }
    func gr(_ p: RGB) -> Double { 100 * log(max(1, p.g) / max(1, p.r)) }
    var strongest = 0.0
    var distant = 0.0
    var winner: Withdrawal?
    for j in stride(from: frames(1.20), to: t.count - frames(2.65), by: frames(0.032)) {
      if j % 10 == 0 { try Task.checkCancellation() }
      var rank = Array(repeating: 0.0, count: a.count)
      var cells = [Int]()
      for i in a.indices {
        let s = a[i].rgb
        let p = s[j]
        let q = s[j + after]
        guard p.r > p.g * 1.02, p.r < 245, p.g > 39, p.g - q.g > 5,
          abs(p.r - q.r) < 14, abs(p.r - s[j - w].r) < 13, p.delta(s[j + w]) < 15,
          min(i % cols, cols - i % cols - 1, i / cols, rows - i / cols - 1) > 4
        else { continue }
        let b = gr(p)
        let change = b - gr(q)
        let drift = abs(gr(s[j - w]) - b)
        guard change > 5, change < 22, drift < 3.4, abs(gr(s[j + tail]) - gr(q)) < 3,
          gr(s[j + w]) < b + 1.5, gr(s[j + w]) > b - 0.45 * change,
          gr(s[j + 2 * w]) > b - 0.83 * change
        else { continue }
        rank[i] = min(change, 12) / (1 + 0.17 * drift + 0.025 * abs(p.r - q.r))
        cells.append(i)
      }
      guard cells.count >= 5 else { continue }
      for i in cells {
        var sum = 0.0
        var count = 0
        var adjacent = 0
        for v in -4...4 {
          for u in -4...4 where u * u + v * v <= 16 {
            let id = i + v * cols + u
            if u * u + v * v <= 5 {
              if rank[id] > 0 { count += 1 }
              sum += rank[id]
            } else if a[id].rgb[j - before].delta(a[id].rgb[j]) > 24 {
              adjacent += 1
            }
          }
        }
        guard count >= 5, adjacent >= 5 else { continue }
        let score = (sum + 2 * rank[i]) * min(1, Double(adjacent) / 10)
        let other = abs((winner?.time ?? t[j]) - t[j]) > 0.85
        if score > strongest {
          if other { distant = strongest }
          strongest = score
          winner = Withdrawal(time: t[j], rect: a[i].rect)
        } else if other {
          distant = max(distant, score)
        }
      }
    }
    guard strongest > 0, distant < 0.65 * strongest else { return nil }
    guard let mark = winner else { return nil }
    // Recentrar en la zona que quedó más pálida. La periferia roja puede
    // cambiar mucho al deslizarse y no representa el centro de la huella.
    guard let m = t.indices.min(by: { abs(t[$0] - mark.time) < abs(t[$1] - mark.time) }) else {
      return nil
    }
    let near = a.indices.filter { i in
      hypot(
        (a[i].rect.midX - mark.rect.midX) * max(1, clip.aspect),
        (a[i].rect.midY - mark.rect.midY) * max(1, 1 / clip.aspect)) <= 0.070
    }
    var weights = [(Int, Double)]()
    for i in near {
      let z = a[i].rgb
      let color = gr(z[m])
      if color >= -1 || color < -42 || z[m].r >= 247 || z[m].g < 36 { continue }
      let amp = color - gr(z[m + after])
      guard amp > 4.0, amp < 22, abs(z[m].r - z[m + after].r) < 15,
        abs(gr(z[m - w]) - color) < 3.75, abs(gr(z[m + after]) - gr(z[m + tail])) < 3.5
      else { continue }
      weights.append((i, exp(color / 4)))
    }
    guard weights.count >= 4 else { return nil }
    let mass = weights.map { $0.1 }.reduce(0, +)
    let midx = weights.map { a[$0.0].rect.midX * $0.1 }.reduce(0, +) / mass
    let midy = weights.map { a[$0.0].rect.midY * $0.1 }.reduce(0, +) / mass
    func d(_ i: Int) -> Double {
      hypot(
        (a[i].rect.midX - midx) * max(1, clip.aspect),
        (a[i].rect.midY - midy) * max(1, 1 / clip.aspect))
    }
    let at = weights.min { d($0.0) < d($1.0) }!.0
    let indices = (m - w)...m + w
    let series = indices.map { j in weights.map { $0.1 * gr(a[$0.0].rgb[j]) }.reduce(0, +) / mass }
    let onset = indices.lowerBound + (series.firstIndex(of: series.max()!) ?? w)
    return Withdrawal(time: t[onset - frames(0.04)], rect: a[at].rect)
  }
}

extension Footprint {
  func locate(_ model: Forest) throws -> Withdrawal? {
    let samples = try grid()
    guard !samples.isEmpty, model.x.count == samples[0].1.count else { return nil }
    let scores = samples.map { model.score($0.1) }
    guard let top = scores.indices.max(by: { scores[$0] < scores[$1] }),
      scores[top] >= 0.35
    else { return nil }
    func center(_ j: Int) -> CGPoint {
      let r = clip.fine[samples[j].0].rect
      return CGPoint(x: r.midX, y: r.midY)
    }
    func distance(_ p: CGPoint, _ q: CGPoint) -> Double {
      hypot((p.x - q.x) * max(1, clip.aspect), (p.y - q.y) * max(1, 1 / clip.aspect))
    }
    let peak = center(top)
    let group = samples.indices.filter {
      scores[$0] >= 0.55 * scores[top] && distance(center($0), peak) < 0.095
    }
    guard group.count >= 4 else { return nil }
    var x = 0.0
    var y = 0.0
    var mass = 0.0
    for j in group {
      let weight = scores[j] * scores[j]
      x += weight * center(j).x
      y += weight * center(j).y
      mass += weight
    }
    let point = CGPoint(x: x / mass, y: y / mass)
    let chosen = samples.indices.min { distance(center($0), point) < distance(center($1), point) }!
    let shift = med(group.map { samples[$0].1[12] })
    let release = event + shift + 0.065
    guard let j = window.min(by: { abs(clip.time[$0] - release) < abs(clip.time[$1] - release) })
    else { return nil }
    return Withdrawal(time: clip.time[j], rect: clip.fine[samples[chosen].0].rect)
  }
}

// Segundo reloj. Nunca extrapola color antes del máximo visible. El inicio
// corresponde al primer cambio sostenido de la silueta cerca del punto.
extension Measurement {
  var fromMovement: Double? { movementIndex.map { end - t[$0] } }
  func detectMovement(in clip: Clip) -> Int? {
    guard contact, c.start > 0, clip.step > 0 else { return nil }
    let i = c.start
    let dt = clip.step
    let left = t.firstIndex { $0 >= release - 1.12 } ?? 0
    let right = t.firstIndex { $0 >= release - 0.71 } ?? 0
    let stop = t.firstIndex { $0 >= release + 0.19 } ?? i
    guard right - left >= 4, i - right >= 7, stop > i,
      (left + 1...stop).allSatisfy({ t[$0] - t[$0 - 1] < max(dt * 2.7, 0.115) })
    else { return nil }
    let cells = clip.fine.filter { z in
      hypot(
        (z.rect.midX - area.rect.midX) * max(1, clip.aspect),
        (z.rect.midY - area.rect.midY) * max(1, 1 / clip.aspect)) < 0.185
    }
    var traces = [[Double]]()
    for z in cells {
      let ref = z.rgb[left..<right].reduce(RGB(), +) / Double(right - left)
      let noise = med(z.rgb[left..<right].map { $0.delta(ref) })
      let after = z.rgb[i...stop].reduce(RGB(), +) / Double(stop - i + 1)
      let contrast = after.delta(ref)
      guard noise < 6, contrast >= max(16, 5 * noise) else { continue }
      let values = z.rgb[left...stop].map { p -> Double in
        let d = max(0, p.delta(ref) - max(3, 2.5 * noise))
        return min(1.0, d / max(15, contrast))
      }
      traces.append(values)
    }
    guard traces.count >= max(6, cells.count / 6) else { return nil }
    // Un cuantil espacial reduce el efecto de un único píxel ruidoso.
    let level = (left...stop).map { j -> Double in
      let sorted = traces.map { $0[j - left] }.sorted()
      return sorted[sorted.count * 2 / 3]
    }
    let base = med(Array(level.prefix(right - left)))
    let peak = med(Array(level[(i - left)...]))
    guard peak > 0.48, base < 0.10 else { return nil }
    let low = base + 0.14 * (peak - base)
    let high = base + 0.49 * (peak - base)
    var j = i - left
    while j > right - left && level[j - 1] > low { j -= 1 }
    let index = j + left
    guard index > right, i - index >= 1,
      (0.035...0.62).contains(release - t[index]), level[j] > low,
      level[j...min(i - left, j + max(1, Int(0.22 / dt)))].contains(where: { $0 >= high }),
      med(Array(level[max(0, j - max(2, Int(0.23 / dt)))..<j])) < low
    else { return nil }
    return index
  }
}

// Segunda lectura de la zona elegida. Las coordenadas de cada cuadro del
// seguimiento se usan para las dos escalas espaciales. Nunca se simula color
// en la oclusión. El ajuste del reloj se almacena separado de la curva.
struct OpticalReview {
  let m: Measurement
  let clip: Clip
  let near, far: [Trace]
  let last: Int
  let t: [Double]
  let start: Int
  let head, tail: Range<Int>
  init(_ value: Measurement, _ movie: Clip) {
    m = value
    clip = movie
    t = movie.time
    start = value.c.start
    let limit = value.shot?.upperBound ?? movie.time.count
    let top = movie.time[value.c.start] + 6.5
    let stop = movie.time[value.c.start..<limit].firstIndex(where: { $0 >= top }) ?? limit
    last = stop
    let lower = movie.time[stop - 1] - 0.45
    tail = (movie.time[value.c.start..<stop].firstIndex(where: { $0 > lower }) ?? (stop - 1))..<stop
    head =
      value.c
      .start..<(movie.time[value.c.start..<stop].firstIndex(where: { $0 >= value.release + 0.08 })
      ?? stop)
    func distance(_ z: Trace) -> Double {
      hypot(
        (z.rect.midX - value.area.rect.midX) * max(1, movie.aspect),
        (z.rect.midY - value.area.rect.midY) * max(1, 1 / movie.aspect))
    }
    near = movie.fine.filter { distance($0) < 0.38 }
    far = movie.traces.filter { distance($0) > 0.285 }
  }
  func center(_ j: Int) -> CGRect {
    if let path = m.path, let shot = m.shot, shot.contains(j) {
      return path.boxes[j - shot.lowerBound]
    }
    return m.area.rect
  }
  func distance(_ z: Trace, _ box: CGRect) -> Double {
    hypot(
      (z.rect.midX - box.midX) * max(1, clip.aspect),
      (z.rect.midY - box.midY) * max(1, 1 / clip.aspect))
  }
  func mean(_ z: Trace, _ range: Range<Int>) -> RGB {
    z.rgb[range].reduce(RGB(), +) / Double(range.count)
  }
  // Los cambios de balance de blancos se comprueban por pares sobre
  // referencias remotas que permanecen visibles en ambos instantes.
  func remoteChange() -> Double {
    let u = far.compactMap { z -> Double? in
      let a = mean(z, head)
      let b = mean(z, tail)
      guard min(a.r, b.r, a.g, b.g) > 23, max(a.r, b.r, a.g, b.g) < 245,
        abs(a.r - b.r) < max(8, b.r * 0.12)
      else { return nil }
      return 100 * log((a.g * b.r) / (a.r * b.g))
    }.sorted()
    return u.count >= max(18, far.count / 3) ? u[u.count / 3] : 0
  }
  // Busca una segunda transición con dirección y contraste semejantes
  // a la retirada medida. La mediana del fondo descuenta los cambios de luz.
  func anotherRelease() -> Double {
    guard clip.step > 0, t.last! > 5.5 else { return 0 }
    let step = max(1, Int((0.105 / clip.step).rounded()))
    let radius = step * 4
    guard start >= radius, start + radius < t.count else { return 0 }
    let cells = near.filter { distance($0, m.area.rect) < 0.255 }
    func response(_ k: Int) -> [Double] {
      let pre = (k - radius)..<(k - 2 * step)
      let post = (k + step)..<(k + 3 * step)
      let ratio = med(
        far.compactMap { z -> Double? in
          let a = mean(z, pre).r
          let b = mean(z, post).r
          return min(a, b) > 24 && abs(a - b) < 0.3 * a ? b / a : nil
        })
      let gain = ratio > 0 ? ratio : 1.0
      return cells.map { z in
        let a = mean(z, pre)
        let b = mean(z, post)
        return (b.r + b.g - (a.r + a.g) * gain) * 0.5
      }
    }
    let ref = response(start)
    let marked = ref.indices.filter { abs(ref[$0]) > 18 }
    guard marked.count >= max(12, cells.count / 12) else { return 0 }
    var best = 0.0
    for i in stride(from: radius, to: t.count - radius, by: step)
    where t[i] > 1.7 && t.last! - t[i] > 1.2 && abs(t[i] - m.release) > 2.5 {
      let other = response(i)
      let match = marked.filter { j in
        other[j] * ref[j] > 0 && abs(other[j]) > max(14, 0.44 * abs(ref[j]))
      }
      // El contacto inicial también puede crear un borde con el mismo
      // signo. Una retirada debe dejar tejido parecido al del final del
      // video durante un instante sostenido antes de la otra maniobra.
      let score = Double(match.count) / Double(marked.count)
      guard score > 0.52, i >= 9 * step, i + 9 * step < t.count else { continue }
      let recovered = match.filter { j in
        let z = cells[j]
        let prior = mean(z, (i - 9 * step)..<(i - 4 * step))
        let after = mean(z, (i + 4 * step)..<(i + 9 * step))
        let final = mean(z, (t.count - 5 * step)..<t.count)
        return after.delta(final) + 4 < prior.delta(final)
      }
      if recovered.count * 2 > match.count { best = max(best, score) }
    }
    return best
  }
  func redRatio() -> Double {
    let cells = near.filter { distance($0, m.area.rect) < 0.145 }
    let span = min(t.count, max(1, Int(0.44 / clip.step)))
    let prior = med(cells.map { mean($0, 0..<span).r })
    let post = med(cells.map { mean($0, tail).r })
    return post / max(1, prior)
  }
  func pool(_ j: Int, _ width: Double) -> RGB {
    let box = center(j)
    var sum = RGB()
    var mass = 0.0
    for z in near {
      let d = distance(z, box) / width
      if d > 2.5 { continue }
      let weight = exp(-0.5 * d * d)
      sum = sum + z.rgb[j] / (1 / weight)
      mass += weight
    }
    return sum / max(1e-8, mass)
  }
  func features() throws -> [Double] {
    guard last > m.c.end, last - start >= 8, !head.isEmpty, !tail.isEmpty else { return [] }
    let elapsed = m.seconds
    let windows = [0.11, 0.25, 0.42, 0.60, 0.80, 1.0, 1.0 + 0.18 / elapsed].map { fraction in
      (start..<last).filter { abs(t[$0] - m.release - fraction * elapsed) <= 0.08 }
    }
    guard windows.allSatisfy({ !$0.isEmpty }) else { return [] }
    var result = [
      elapsed, m.release - t[m.movementIndex ?? start], m.spread / elapsed,
      Double(m.zones), m.c.amplitude, m.reference == "meseta_seguida" ? 1.0 : 0.0,
    ]
    let samples = Set(windows.flatMap { $0 } + Array(head) + Array(tail)).sorted()
    var levels = [Double](repeating: 1, count: last)
    var colors = Array(repeating: [RGB](repeating: RGB(), count: last), count: 3)
    for j in samples {
      try Task.checkCancellation()
      levels[j] = max(
        1,
        med(
          far.compactMap { z in
            let v = z.rgb[j]
            return min(v.r, v.g, v.b) > 18 && max(v.r, v.g, v.b) < 248 ? v.r : nil
          }))
      colors[0][j] = m.area.rgb[j]
      colors[1][j] = pool(j, 0.030)
      colors[2][j] = pool(j, 0.050)
    }
    let reference = med(Array(levels[tail]))
    for row in colors {
      for channel in 0...2 {
        var signal = [Double](repeating: 0, count: last)
        for i in samples {
          let c = row[i]
          if channel == 0 {
            signal[i] = 100 * log(max(1, c.g) / max(1, c.r))
          } else {
            signal[i] = (channel == 1 ? c.g : c.r) * reference / levels[i]
          }
        }
        let baseline = med(Array(signal[tail]))
        let amp = med(Array(signal[head])) - baseline
        let scale = max(channel == 0 ? 3.0 : 6.0, abs(amp))
        result.append(amp)
        result.append(med(signal[tail].map { abs($0 - baseline) }) / scale)
        for u in windows { result.append((med(u.map { signal[$0] }) - baseline) / scale) }
      }
    }
    return result
  }
}

// Señal de luz local. Contraste de canales en el punto y a tres escalas
// alrededor de él. No se introduce la duración del video ni la posición.
extension OpticalReview {
  func colorVector() throws -> [Double] {
    guard last - start >= 6, !head.isEmpty, !tail.isEmpty, m.seconds > 0 else { return [] }
    let bins = [0.0, 0.12, 0.27, 0.46, 0.68, 0.90, 1.1]
    let samples =
      bins.map { q -> [Int] in
        let center = m.release + q * m.seconds
        let width = min(0.10, max(0.043, m.seconds * 0.065, clip.step * 0.72))
        return (start..<last).filter { abs(t[$0] - center) <= width }
      } + [Array(tail)]
    guard samples.allSatisfy({ !$0.isEmpty }) else { return [] }
    let indices = Set(samples.flatMap { $0 }).sorted()
    func median(_ a: [RGB]) -> RGB {
      RGB(r: med(a.map { $0.r }), g: med(a.map { $0.g }), b: med(a.map { $0.b }))
    }
    // Solo referencias visibles y sin saturar en ambos tiempos.
    let remote = far.compactMap { z -> (Trace, RGB)? in
      let b = mean(z, tail)
      guard min(b.r, b.g, b.b) > 19, max(b.r, b.g, b.b) < 243 else { return nil }
      return (z, b)
    }
    var rows = Array(repeating: Array(repeating: RGB(), count: last), count: 4)
    for j in indices {
      try Task.checkCancellation()
      let ratios = remote.compactMap { z, b -> RGB? in
        let a = z.rgb[j]
        guard min(a.r, a.g, a.b) > 18, max(a.r, a.g, a.b) < 245,
          abs(a.r - b.r) < max(12, 0.24 * b.r)
        else { return nil }
        return RGB(r: a.r / b.r, g: a.g / b.g, b: a.b / b.b)
      }
      let light = ratios.count >= 15 ? median(ratios) : RGB(r: 1, g: 1, b: 1)
      for (k, c) in [m.area.rgb[j], pool(j, 0.025), pool(j, 0.045), pool(j, 0.07)].enumerated() {
        rows[k][j] = RGB(r: c.r / light.r, g: c.g / light.g, b: c.b / light.b)
      }
    }
    var features = [Double]()
    for row in rows {
      let p = samples.map { w in median(w.map { row[$0] }) }
      let end = p.last!
      let v = p.dropLast().map { RGB(r: $0.r - end.r, g: $0.g - end.g, b: $0.b - end.b) }
      let peak = v[0]
      let a = max(4, peak.g)
      let amp = max(2, peak.g - peak.r)
      let base = max(30, end.g)
      let norm = max(30, v.reduce(0) { $0 + max(0, $1.g) * max(0, $1.g) })
      let rSlope = v.reduce(0) { $0 + max(0, $1.g) * $1.r } / norm
      let bSlope = v.reduce(0) { $0 + max(0, $1.g) * $1.b } / norm
      let blue = v.reduce(0) { $0 + abs($1.b - bSlope * $1.g) } / (a * Double(v.count))
      let red = v.reduce(0) { $0 + abs($1.r - rSlope * $1.g) } / (a * Double(v.count))
      features += [
        peak.r / a, peak.b / a, peak.r / base, peak.g / base, peak.b / base,
        (peak.g - peak.r) / base, (peak.g - peak.b) / base, rSlope, bSlope, red, blue,
        (peak.r + peak.b) / (2 * a), abs(peak.r - peak.b) / a,
      ]
      for u in [v[1], v[2], v[3], v[4]] {
        features += [u.r / a, u.b / a, (u.g - u.r) / amp, u.g / a]
      }
    }
    return features.allSatisfy({ $0.isFinite }) ? features : []
  }
}

// Filtro temporal sobre los cuatro tamaños de la zona. El modo estricto
// exige además acuerdo con el bosque de contrastes entre canales.
// Las puntuaciones no son probabilidades clínicas.
struct GlareGate: Decodable {
  let cutoff: Double
  let strict: Double
  let forest: Forest
  let spectral: Forest
  static func load(_ url: URL) throws -> GlareGate {
    let gate = try JSONDecoder().decode(GlareGate.self, from: Data(contentsOf: url))
    guard gate.strict > 0, gate.strict <= gate.cutoff, gate.cutoff <= 1,
      [gate.forest, gate.spectral].allSatisfy({ $0.x.count == 116 && !$0.trees.isEmpty })
    else { throw Problem("Filtro de reflejos incompatible.") }
    return gate
  }
  func score(_ v: [Double], strictMode: Bool) -> Double? {
    guard v.count == 116, v.allSatisfy({ $0.isFinite }) else { return nil }
    let global = forest.score(v)
    return strictMode ? max(global, spectral.score(v)) : global
  }
  func review(_ m: Measurement, _ r: OpticalReview, strictMode: Bool, corroborate: Bool = false) throws -> Measurement {
    let level = strictMode ? "estricto" : "equilibrado"
    if r.globalFlash() {
      throw Withdrawal(
        time: m.release, rect: m.area.rect,
        detail:
          "El fondo y el dedo cambian de color al mismo tiempo. Repite con luz estable y balance de blancos fijo.",
        lightCheck: level)
    }
    let v = try r.colorVector()
    let value = score(v, strictMode: strictMode)
    guard let value, value.isFinite, value < (strictMode ? strict : cutoff) else {
      // Una única región, después de todos los vetos y del salto global.
      // No se cambia el comienzo ni se exploran nuevos puntos o recortes.
      if corroborate, strictMode, strict == Consensus.baseline, let value,
        let general = score(v, strictMode: false),
        Consensus.eligible(strict: value, general: general) {
        let spatial = try r.spatialColor()
        if Consensus.agrees(spatial) {
          var recovered = m
          recovered.lightCheck = "consenso_ampliado"
          return recovered
        }
      }
      let reason =
        value == nil
        ? "Faltan cuadros para descartar un cambio de luz. Graba varios segundos después de retirar el dedo."
        : "El cambio de color se parece a un reflejo. Repite la toma con luz difusa y sin mover la cámara."
      throw Withdrawal(
        time: m.release, rect: m.area.rect, detail: reason, lightCheck: level,
        insufficientColor: value == nil)
    }
    var result = m
    result.lightCheck = level
    return result
  }
}

// Detectar un salto común de G/R cerca de la retirada, incluso cuando
// la luz se normaliza muy pronto o el fondo es oscuro. Se comparan
// instantes vecinos para separar el salto de una deriva gradual.
extension OpticalReview {
  func globalFlash() -> Bool {
    guard far.count >= 24, clip.step > 0 else { return false }
    let radius = max(1, Int((0.085 / clip.step).rounded()))
    let lower = t.firstIndex { $0 >= m.release - 0.72 } ?? start
    let upper = t.firstIndex { $0 > m.release + 0.14 } ?? last
    let first = max(lower, radius)
    let stop = min(upper, t.count - radius + 1)
    guard first < stop else { return false }
    for j in first..<stop {
      var seen = 0
      var rising = 0
      for z in far {
        let a = mean(z, (j - radius)..<j)
        let b = mean(z, j..<(j + radius))
        guard min(a.g, b.g, a.r, b.r) > 15, max(a.g, b.g, a.r, b.r) < 245,
          abs(a.r - b.r) < max(6, 0.12 * a.r)
        else { continue }
        seen += 1
        if b.g * a.r > 1.055 * a.g * b.r && b.g - a.g > 1.4 { rising += 1 }
      }
      if seen >= max(20, far.count / 3), rising * 10 >= seen * 6 { return true }
    }
    return false
  }
}

// Contraste entre el tejido seguido y su entorno en ocho instantes del retorno.
// Los pesos espaciales siguen la trayectoria y se expresan en fracciones del lado corto.
extension OpticalReview {
  func spatialColor() throws -> [Double] {
    guard m.seconds > 0, last - start >= 6, !tail.isEmpty else { return [] }
    let fractions = [0.0, 0.085, 0.18, 0.28, 0.40, 0.54, 0.72, 0.92, 1.12]
    let windows = fractions.map { f in
      (start..<last).filter { abs(t[$0] - m.release - m.seconds * f) <= max(clip.step * 0.82, min(0.085, 0.042 + 0.028*m.seconds)) }
    } + [Array(tail)]
    guard windows.allSatisfy({ !$0.isEmpty }) else { return [] }
    let target = Set(windows.flatMap { $0 }).sorted()
    func median(_ v: [RGB]) -> RGB { RGB(r: med(v.map { $0.r }), g: med(v.map { $0.g }), b: med(v.map { $0.b })) }
    func minus(_ p: RGB, _ q: RGB) -> RGB { RGB(r:p.r-q.r, g:p.g-q.g, b:p.b-q.b) }
    func correct(_ p: RGB, _ q: RGB) -> RGB {
      RGB(r:p.r/max(q.r,1),g:p.g/max(q.g,1),b:p.b/max(q.b,1))
    }
    var rows = Array(repeating:Array(repeating:RGB(),count:last),count:6)
    let remote = far.compactMap { z -> (Trace, RGB)? in
      let b = mean(z, tail)
      return min(b.r,b.g,b.b) > 19 && max(b.r,b.g,b.b) < 243 ? (z,b) : nil
    }
    for j in target {
      try Task.checkCancellation()
      let ratios = remote.compactMap { z, b -> RGB? in
        let a = z.rgb[j]
        guard min(a.r,a.g,a.b) > 18, max(a.r,a.g,a.b) < 245, abs(a.r-b.r) < max(12,0.24*b.r) else { return nil }
        return correct(a,b)
      }
      let light = ratios.count >= 15 ? median(ratios) : RGB(r:1,g:1,b:1)
      func fix(_ p: RGB) -> RGB { RGB(r:p.r/light.r, g:p.g/light.g, b:p.b/light.b) }
      let rect = center(j)
      var cells = [[RGB]](repeating:[],count:3)
      for z in near {
        let d = distance(z,rect)
        if d < 0.14 { cells[d < 0.046 ? 0 : (d < 0.088 ? 1 : 2)].append(fix(z.rgb[j])) }
      }
      guard cells.allSatisfy({ !$0.isEmpty }) else { return [] }
      let a = fix(m.area.rgb[j])
      let b = median(cells[0])
      let c = median(cells[1])
      let d = median(cells[2])
      let view = [a,b,c,minus(a,c),minus(b,d),minus(a,d)]
      for k in view.indices { rows[k][j]=view[k] }
    }
    var result=[Double]()
    for row in rows {
      let all = windows.map { w in median(w.map { row[$0] }) }
      let base = all.last!
      let signal = all.dropLast().map { minus($0,base) }
      let front = median(Array(signal.prefix(3)))
      let late = median(Array(signal[6...]))
      let drop = minus(front,late)
      let maxG = max(3,front.g)
      let contrast = max(2.0,front.g-front.r)
      let avg = signal.reduce(RGB(),+) / Double(signal.count)
      let centered = signal.map { minus($0,avg) }
      let norm = max(12,centered.reduce(0.0) { $0+$1.g*$1.g })
      let red = centered.reduce(0.0) { $0+$1.r*$1.g }/norm
      let blue = centered.reduce(0.0) { $0+$1.b*$1.g }/norm
      let redErr = med(centered.map { abs($0.r-red*$0.g) }) / maxG
      let blueErr = med(centered.map { abs($0.b-blue*$0.g) }) / maxG
      let slopes = signal.filter { $0.g > max(2,front.g*0.19) }
      let rs = slopes.map { $0.r/$0.g }
      let bs = slopes.map { $0.b/$0.g }
      let r = med(rs), b = med(bs)
      let first = median(Array(signal[1...3]))
      result += [front.r/maxG,front.b/maxG,drop.r/max(3,drop.g),drop.b/max(3,drop.g),
                 red,blue,redErr,blueErr,r,b,med(rs.map { abs($0-r) }),med(bs.map { abs($0-b) }),
                 (front.g-front.b)/contrast,(front.g+front.r-2*front.b)/contrast,
                 first.r/max(3,first.g),first.b/max(3,first.g)]
      for q in [2,4,6] {
        let v=signal[q]
        result += [(v.g-v.r)/contrast,(v.g-v.b)/contrast,v.g/maxG]
      }
    }
    return result.allSatisfy({ $0.isFinite }) ? result : []
  }
}

// A spatial vote uses the SAME automatic measurement and never asks the
// tracker for a replacement if color is inconclusive.
struct SpatialFilter {
  let model: Forest
  init(_ forest: Forest) throws {
    guard forest.x.count == 266, forest.trees.count == 128 else {
      throw Problem("Modelo de contraste espacial incompatible.")
    }
    model = forest
  }
  struct Vote {
    let stable: Bool
    let combined: Double
    let red: Double
    let previous: Double
    var initial: Bool { stable && combined < 0.260 }
    var accepted: Bool {
      stable && (previous < 0.212 || (combined < 0.260 && red < 0.22))
    }
  }

  func vote(_ color: [Double], _ spatial: [Double], previous: Double) -> Vote? {
    guard color.count == 116, spatial.count == 150, previous.isFinite,
      color.allSatisfy({ $0.isFinite }), spatial.allSatisfy({ $0.isFinite }) else { return nil }
    let idx = [0, 2, 4, 8, 14, 25, 27, 29, 33, 39]
    let red = idx.map { spatial[$0] }
    let blue = idx.map { spatial[$0 + 1] }
    let r = med(red)
    let b = med(blue)
    let stable = r > -0.65 && b > -0.60 && b < 0.85
      && med(red.map { abs($0 - r) }) < 0.18 && med(blue.map { abs($0 - b) }) < 0.18
    let extra = model.score(color + spatial)
    guard extra.isFinite else { return nil }
    return Vote(stable: stable, combined: (previous + extra) * 0.5, red: r, previous: previous)
  }

  func review(_ m: Measurement, _ optics: OpticalReview, gate: GlareGate) throws -> Measurement {
    func reject(_ comment: String, missing: Bool = false) -> Withdrawal {
      Withdrawal(time: m.release, rect: m.area.rect, detail: comment, lightCheck: "espacial",
                 insufficientColor: missing)
    }
    guard !optics.globalFlash() else {
      throw reject("El fondo y el dedo cambian de color al mismo tiempo. Repite con luz estable y balance de blancos fijo.")
    }
    let rgb = try optics.colorVector()
    guard let previous = gate.score(rgb, strictMode: true),
      let value = try vote(rgb, optics.spatialColor(), previous: previous) else {
      throw reject("Faltan muestras de color en la zona seguida o a su alrededor.", missing: true)
    }
    guard value.stable else {
      throw reject("Los cambios de color son irregulares. Comprueba las sombras y el movimiento del dedo.")
    }
    guard value.accepted else {
      throw reject("El cambio de color se parece a un reflejo. Repite con luz difusa y sin mover la cámara.")
    }
    var result = m
    result.lightCheck = "espacial"
    return result
  }
}

// Los dos bosques observan señales relacionadas. La concordancia entre
// escalas es un control empírico y no una probabilidad independiente.
enum Consensus {
  static let baseline = 0.212
  static func eligible(strict: Double, general: Double) -> Bool {
    strict >= baseline && strict < 0.40 && general >= 0 && general < 0.17
  }

  static func agrees(_ spatial: [Double]) -> Bool {
    guard spatial.count == 150, spatial.allSatisfy({ $0.isFinite }) else { return false }
    // Centro rastreado y mediana de celdas centrales. En ambos se
    // comparan inicio, descenso, pendiente, cociente y primera ventana.
    let indices = [0, 2, 4, 8, 14, 25, 27, 29, 33, 39]
    let red = indices.map { spatial[$0] }
    let blue = indices.map { spatial[$0+1] }
    let r = med(red), b = med(blue)
    return r > -0.45 && r < 0.20 && b > 0.15 && b < 0.80
      && med(red.map { abs($0-r) }) < 0.06 && med(blue.map { abs($0-b) }) < 0.10
  }
}

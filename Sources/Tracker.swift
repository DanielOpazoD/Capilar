import AVFoundation
import Accelerate
import Foundation

// Plantilla de textura sobre el rojo. El color de recuperación se estima
// en otra etapa. No arrastrar una plantilla perdida hacia una piel distinta.
struct PixelFrame {
  let bytes: [UInt8]
  let width, height: Int
  func within(_ x: Int, _ y: Int, _ margin: Int) -> Bool {
    x >= margin && y >= margin && x + margin < width && y + margin < height
  }
  func color(_ x: Int, _ y: Int, _ radius: Int) -> RGB {
    var r = 0
    var g = 0
    var b = 0
    for row in (y - radius)...(y + radius) {
      var i = (row * width + x - radius) * 3
      for _ in -radius...radius {
        r += Int(bytes[i])
        g += Int(bytes[i + 1])
        b += Int(bytes[i + 2])
        i += 3
      }
    }
    let pixels = Double((2 * radius + 1) * (2 * radius + 1))
    return RGB(r: Double(r) / pixels, g: Double(g) / pixels, b: Double(b) / pixels)
  }
  func texture(_ x: Int, _ y: Int, _ offsets: [Int]) -> [Double] {
    let i = (y * width + x) * 3
    return offsets.map { Double(bytes[i + $0]) }
  }
}

struct Patch {
  let weights: [Double]
  let offsets: [Int]
  let std: Double
  init(_ a: PixelFrame, _ x: Int, _ y: Int, _ radius: Int) {
    let skip = max(1, radius / 6)
    var indices = [Int]()
    for dy in stride(from: -radius, through: radius, by: skip) {
      for dx in stride(from: -radius, through: radius, by: skip) {
        indices.append((dy * a.width + dx) * 3)
      }
    }
    offsets = indices
    let p = a.texture(x, y, indices)
    let average = p.reduce(0, +) / Double(p.count)
    let centered = p.map { $0 - average }
    let norm = sqrt(centered.map { $0 * $0 }.reduce(0, +))
    std = norm / sqrt(Double(p.count))
    weights = centered.map { $0 / max(0.0001, norm) }
  }

  func match(_ img: PixelFrame, _ x: Int, _ y: Int) -> Double {
    let center = (y * img.width + x) * 3
    var s = 0.0
    var ss = 0.0
    var cross = 0.0
    for i in offsets.indices {
      let v = Double(img.bytes[center + offsets[i]])
      s += v
      ss += v * v
      cross += weights[i] * v
    }
    let variance = ss - s * s / Double(offsets.count)
    guard variance > Double(offsets.count) * 5 else { return 0 }
    return cross / sqrt(variance)
  }
}

struct Trajectory {
  let boxes: [CGRect]
  let quality: [Double]
  let reference: String
  let pixels: Double
}

// El búfer pertenece al vídeo abierto. No se serializa ni se comparte entre clips.
struct PalmFrames {
  static let pixelLimit = 42_000_000

  static func scale(_ size: CGSize, count: Int) -> Double {
    let budget = sqrt(Double(pixelLimit) / Double(count) / (size.width * size.height))
    return min(1, 320 / max(size.width, size.height), budget)
  }

  let url: URL
  let frames: [PixelFrame]
}

// Ambas rutas muestrean los mismos centros de píxel. Las filas del búfer
// original pueden incluir relleno o cambiar de tamaño entre fotogramas.
struct FrameMapper {
  let sz: CGSize
  let orient: CGAffineTransform
  let w, h: Int
  private var lut = [Int]()
  private var direct = false
  private var previousStride = 0, previousWidth = 0, previousHeight = 0

  init(sz: CGSize, orient: CGAffineTransform, w: Int, h: Int) {
    self.sz = sz
    self.orient = orient
    self.w = w
    self.h = h
  }

  mutating func frame(_ ptr: UnsafePointer<UInt8>, row: Int, width: Int, height: Int) -> PixelFrame {
    if row != previousStride || width != previousWidth || height != previousHeight {
      let bounds = CGRect(origin: .zero, size: sz).applying(orient)
      lut.removeAll(keepingCapacity: true)
      let inverse = orient.inverted()
      direct = width == w && height == h
      for y in 0..<h {
        for x in 0..<w {
          let display = CGPoint(
            x: bounds.minX + (Double(x) + 0.5) * bounds.width / Double(w),
            y: bounds.minY + (Double(y) + 0.5) * bounds.height / Double(h))
          let raw = display.applying(inverse)
          let col = max(0, min(width - 1, Int(raw.x * Double(width) / sz.width)))
          let line = max(0, min(height - 1, Int(raw.y * Double(height) / sz.height)))
          if line != y || col != x { direct = false }
          lut.append(line * row + col * 4)
        }
      }
      previousStride = row
      previousWidth = width
      previousHeight = height
    }
    var buffer = [UInt8](repeating: 0, count: 3 * w * h)
    // Usar SIMD solo si cada centro de píxel coincide con la tabla exacta.
    // Conservar el paso de fila de Core Video y descartar alfa sin desmultiplicar.
    if direct {
      var src = vImage_Buffer(data: UnsafeMutableRawPointer(mutating: ptr),
                              height: vImagePixelCount(h), width: vImagePixelCount(w), rowBytes: row)
      let status = buffer.withUnsafeMutableBytes { bytes in
        var dst = vImage_Buffer(data: bytes.baseAddress, height: src.height, width: src.width, rowBytes: w * 3)
        return vImageConvert_BGRA8888toRGB888(&src, &dst, vImage_Flags(kvImageDoNotTile))
      }
      if status == kvImageNoError { return PixelFrame(bytes: buffer, width: w, height: h) }
    }
    for k in lut.indices {
      let p = ptr.advanced(by: lut[k])
      buffer[3 * k] = p[2]
      buffer[3 * k + 1] = p[1]
      buffer[3 * k + 2] = p[0]
    }
    return PixelFrame(bytes: buffer, width: w, height: h)
  }
}

struct Footage {
  let frames: [PixelFrame]
  let first: Int
  let w, h: Int
  let aspect: Double
  let second: Double

  static func decode(_ url: URL, _ clip: Clip, from index: Int, seconds: Double = 6.9, palmar: Bool = false) throws
    -> Footage
  {
    let asset = AVURLAsset(url: url)
    guard let track = asset.tracks(withMediaType: .video).first else {
      throw Problem("Pista no disponible.")
    }
    let sz = track.naturalSize
    let orient = palmar ? track.preferredTransform : CGAffineTransform.identity
    let scale = palmar ? PalmFrames.scale(sz, count: clip.time.count) : min(1, 448 / max(sz.width, sz.height))
    let originalW = 2 * Int(sz.width * scale / 2)
    let originalH = 2 * Int(sz.height * scale / 2)
    let dims: [String: Any] = [
      kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
      kCVPixelBufferWidthKey as String: originalW, kCVPixelBufferHeightKey as String: originalH,
    ]
    let reader = try AVAssetReader(asset: asset)
    let t0 = clip.offset + clip.time[index]
    let start = max(0, t0 - 0.05)
    reader.timeRange = CMTimeRange(
      start: CMTime(seconds: start, preferredTimescale: 60000),
      duration: CMTime(seconds: seconds + 0.13, preferredTimescale: 60000))
    let out = AVAssetReaderTrackOutput(track: track, outputSettings: dims)
    out.alwaysCopiesSampleData = false
    guard reader.canAdd(out) else { throw Problem("Error de lectura para seguimiento.") }
    reader.add(out)
    guard reader.startReading() else { throw Problem("No se pudo iniciar el seguimiento.") }
    defer { if reader.status == .reading { reader.cancelReading() } }
    let rotated = abs(orient.b) > 0.5
    let w = rotated ? originalH : originalW
    let h = rotated ? originalW : originalH
    guard min(w, h) >= 90 else { throw Problem("Faltan píxeles para localizar la textura.") }
    var result = [PixelFrame]()
    var mapper = FrameMapper(sz: sz, orient: orient, w: w, h: h)
    while let sample = out.copyNextSampleBuffer() {
      try Task.checkCancellation()
      let i = index + result.count
      if i >= clip.time.count || clip.time[i] - clip.time[index] > seconds
        || (result.count + 1) * w * h > 44_000_000
      {
        break
      }
      let pts = CMSampleBufferGetPresentationTimeStamp(sample).seconds - clip.offset
      if pts < clip.time[i] - 0.003 { continue }
      if abs(pts - clip.time[i]) > 0.003 { break }
      guard let pb = CMSampleBufferGetImageBuffer(sample) else { break }
      CVPixelBufferLockBaseAddress(pb, .readOnly)
      defer { CVPixelBufferUnlockBaseAddress(pb, .readOnly) }
      guard let ptr = CVPixelBufferGetBaseAddress(pb)?.assumingMemoryBound(to: UInt8.self) else {
        break
      }
      let row = CVPixelBufferGetBytesPerRow(pb)
      let width = CVPixelBufferGetWidth(pb)
      let height = CVPixelBufferGetHeight(pb)
      result.append(mapper.frame(ptr, row: row, width: width, height: height))
    }
    guard result.count >= 12 else {
      throw Problem("No se encontró textura suficiente después de la retirada.")
    }
    return Footage(
      frames: result, first: index, w: w, h: h, aspect: clip.aspect, second: clip.time[index])
  }
}

private func ratio(_ p: RGB) -> Double { 100 * log(max(1, p.g) / max(1, p.r)) }

struct Walk {
  let tracks: [[RGB]]
  let rects: [CGRect]
  let points: [CGPoint]
  let quality: [Double]
  let size: Int
  let start: Int
  let resolution: Double
  var length: Int { points.count }

  // Una única trayectoria. Truncarla conserva los cuadros y sus marcas de tiempo.
  func prefix(_ count: Int) -> Walk {
    Walk(
      tracks: tracks.map { Array($0.prefix(count)) }, rects: rects,
      points: Array(points.prefix(count)), quality: Array(quality.prefix(count)),
      size: size, start: start, resolution: resolution)
  }

  static func trace(_ film: Footage, at pos: CGPoint, offset: Int = 0) throws -> Walk {
    let w = film.w
    let h = film.h
    let side = Double(min(w, h))
    let radius = max(8, Int((side * 0.075).rounded()))
    let search = max(4, min(14, Int(side * 0.047)))
    let cell = max(1, Int((side * 0.011).rounded()))
    var x = Int((pos.x * Double(w)).rounded())
    var y = Int((pos.y * Double(h)).rounded())
    guard offset >= 0 && offset < film.frames.count, film.frames[offset].within(x, y, radius + 2)
    else { throw Problem("El punto de presión está muy cerca del borde.") }
    let template = Patch(film.frames[offset], x, y, radius)
    guard template.std > 4.8 else { throw Problem("La zona carece de textura para seguirla.") }
    var boxes = [CGRect]()
    for a in -2...2 {
      for b in -2...2 {
        if a * a + b * b > 5 { continue }
        let size = 2 * cell + 1
        boxes.append(CGRect(x: b * size - cell, y: a * size - cell, width: size, height: size))
      }
    }
    var signals = Array(repeating: [RGB](), count: boxes.count)
    var centers = [CGPoint]()
    var qualities = [Double]()
    for j in offset..<film.frames.count {
      if j % 10 == 0 { try Task.checkCancellation() }
      let img = film.frames[j]
      var best = -1.0
      var quality = -1.0
      var xi = x
      var yi = y
      func evaluate(_ u: Int, _ v: Int) {
        if !img.within(u, v, max(radius, cell * 5 + 2)) { return }
        let score = template.match(img, u, v)
        let shift = Double((x - u) * (x - u) + (y - v) * (y - v)) / Double(search * search)
        let weight = score - 0.057 * shift
        if weight > best {
          best = weight
          xi = u
          yi = v
          quality = score
        }
      }
      evaluate(x, y)
      if j > offset {
        let skip = max(2, search / 4)
        for dy in stride(from: -search, through: search, by: skip) {
          for dx in stride(from: -search, through: search, by: skip) { evaluate(x + dx, y + dy) }
        }
        let qx = xi
        let qy = yi
        for dy in -skip...skip { for dx in -skip...skip { evaluate(qx + dx, qy + dy) } }
      }
      guard quality >= 0.72, abs(xi - x) < search, abs(yi - y) < search else { break }
      x = xi
      y = yi
      for (l, r) in boxes.enumerated() {
        signals[l].append(img.color(x + Int(r.minX) + cell, y + Int(r.minY) + cell, cell))
      }
      centers.append(CGPoint(x: Double(x) / Double(w), y: Double(y) / Double(h)))
      qualities.append(quality)
    }
    return Walk(
      tracks: signals,
      rects: boxes.map {
        CGRect(
          x: $0.minX / Double(w), y: $0.minY / Double(h), width: $0.width / Double(w),
          height: $0.height / Double(h))
      }, points: centers, quality: qualities, size: cell, start: film.first + offset,
      resolution: side)
  }
}

extension Engine {
  func tracking(_ clip: Clip, walk: Walk) throws -> Measurement {
    let n = walk.length
    let start = walk.start
    let dt = clip.step
    let t = clip.time
    func frames(_ s: Double) -> Int { max(1, Int((s / dt).rounded())) }
    guard n >= frames(1.22), n > 20 else {
      throw Problem("Se perdió la zona antes de estabilizar la curva.")
    }
    let k = frames(0.045)
    let hold = frames(0.18)
    let plateau = frames(0.6)
    var pool = [Candidate]()
    for (j, color) in walk.tracks.enumerated() {
      guard color[0].r > color[0].g * 1.02, color[0].r > color[0].b, color[0].r < 248,
        color[0].g > 28
      else { continue }
      let values = color.map(ratio)
      var y = values
      for i in values.indices {
        let group = values[max(0, i - k)...min(n - 1, i + k)]
        y[i] = group.reduce(0, +) / Double(group.count)
      }
      let i = (0...min(n / 4, frames(0.12))).max { y[$0] < y[$1] }!
      let peak = y[i]
      let last = min(n - 1, frames(6.4))
      let tail = last - plateau...last
      let baseline = med(Array(y[tail]))
      let amp = peak - baseline
      let noise = med(y[tail].map { abs($0 - baseline) })
      guard amp > max(2.5, noise * 5), amp < 22,
        abs(med(Array(y[tail].prefix(hold))) - med(Array(y[tail].suffix(hold))))
          < max(1.0, amp * 0.17),
        abs(color[i].r - color[last].r) < max(16, 0.085 * color[i].r),
        y[i...last].max()! < peak + max(0.85, 0.13 * amp)
      else { continue }
      let limit = baseline + 0.10 * amp
      var end = 0
      for l in i + 1..<(last - hold) where y[l] <= limit {
        if y[l..<l + hold].filter({ $0 <= limit + max(0.05 * amp, noise) }).count * 5 >= hold * 4 {
          end = l
          break
        }
      }
      guard end > i, t[start + end] - t[start + i] > 0.20, t[start + last] - t[start + end] > 0.42,
        (i...end).allSatisfy({ abs(color[$0].r - color[i].r) < 20 }),
        (i + 1...end).allSatisfy({ t[start + $0] - t[start + $0 - 1] < max(0.115, 2.6 * dt) }),
        med(y[end...last].map { abs($0 - baseline) }) < max(1.25, amp * 0.26)
      else { continue }
      var l = i
      let shape = model.x.map { x -> Double in
        while l < last && t[start + l] < t[start + i] + x * (t[start + end] - t[start + i]) {
          l += 1
        }
        return (y[l] - baseline) / amp
      }
      let score = model.score(shape)
      guard score >= 0.58 else { continue }
      let times = Array(t[start..<start + n])
      let (duration, power, loss) = recover(times, y, i, end, last + 1, baseline, amp)
      guard loss < 0.14,
        let fit = (i + 1...last).first(where: { times[$0] - times[i] >= duration }),
        times[last] - times[fit] > 0.40
      else { continue }
      end = fit
      for v in i...last {
        y[v] = baseline + amp * exp(-2.302585093 * pow((times[v] - times[i]) / duration, power))
      }
      let strength = score * sqrt(amp) / (0.75 + noise + 4 * loss)
      pool.append(
        Candidate(
          trace: j, start: i, end: end, onset: 0, baseline: baseline, peak: peak,
          strength: strength, score: score, smoothed: y))
    }
    guard pool.count >= 3 else {
      throw Problem("Se siguió la zona, pero no hubo tres curvas de recuperación concordantes.")
    }
    let times = pool.map { t[start + $0.end] - t[start + $0.start] }
    let median = med(times)
    let members = pool.indices.filter { abs(times[$0] - median) <= max(0.32, 0.34 * median) }
    guard members.count >= 3, members.count * 3 >= 2 * pool.count else {
      throw Problem("El seguimiento no concuerda en el tejido vecino.")
    }
    let reference = med(members.map { times[$0] })
    let spread = med(members.map { abs(times[$0] - reference) })
    guard spread < min(0.42, max(0.14, reference * 0.23)) else {
      throw Problem("El seguimiento muestra recuperaciones incompatibles.")
    }
    func penalty(_ k: Int) -> Double {
      let r = walk.rects[pool[k].trace]
      let d = hypot(r.midX / r.width, r.midY / r.height)
      return abs(times[k] - reference) / max(0.6, reference) + d * 0.105 - 0.015 * pool[k].strength
    }
    let best = members.min { penalty($0) < penalty($1) }!
    let selected = pool[best]
    let framesRange = start..<start + n
    let localRect = walk.rects[selected.trace]
    let boxes = walk.points.map { localRect.offsetBy(dx: $0.x, dy: $0.y) }
    var raw = Array(repeating: RGB(), count: t.count)
    var curve = Array(repeating: 0.0, count: t.count)
    raw.replaceSubrange(framesRange, with: walk.tracks[selected.trace])
    curve.replaceSubrange(framesRange, with: selected.smoothed)
    let c = Candidate(
      trace: selected.trace, start: selected.start + start, end: selected.end + start, onset: start,
      baseline: selected.baseline, peak: selected.peak, strength: selected.strength,
      score: selected.score, smoothed: curve)
    let displacement = walk.points.map {
      hypot(
        ($0.x - walk.points[0].x) * max(clip.aspect, 1),
        ($0.y - walk.points[0].y) * max(1 / clip.aspect, 1))
    }.max()!
    let path = Trajectory(
      boxes: boxes, quality: walk.quality, reference: "meseta_seguida",
      pixels: displacement * walk.resolution)
    return Measurement(
      c: c, t: t, area: Trace(rect: boxes[selected.start], rgb: raw), spread: spread,
      zones: members.count, contact: true, local: true, shot: framesRange, path: path)
  }
}

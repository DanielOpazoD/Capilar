import AVFoundation
import Foundation

// El motor de contacto trabaja siempre en la misma retícula de muestras.
// Solo la presentación y las marcas del observador se convierten al espacio mostrado.
struct SensorGrid {
  let traces, fine: [Trace]
  let aspect: Double
  let display: CGAffineTransform

  func clip(_ video: Clip) -> Clip {
    Clip(time: video.time, traces: traces, aspect: aspect, offset: video.offset, fine: fine)
  }

  func convert(_ work: () throws -> Measurement) throws -> Measurement {
    func box(_ r: CGRect) -> CGRect { r.applying(display).standardized }
    do {
      let m = try work()
      let route = m.path.map {
        Trajectory(
          boxes: $0.boxes.map(box), quality: $0.quality, reference: $0.reference, pixels: $0.pixels)
      }
      return Measurement(
        c: m.c, t: m.t, area: Trace(rect: box(m.area.rect), rgb: m.area.rgb), spread: m.spread,
        zones: m.zones, contact: m.contact, local: m.local, shot: m.shot, path: route)
    } catch let h as Withdrawal {
      throw Withdrawal(time: h.time, rect: box(h.rect), detail: h.detail)
    }
  }
}

enum Reader {
  private static let minimumSpacing = 0.012

  // Misma regla de negro inicial que la rejilla gruesa. Basta una
  // celda con media verde >= 4. Se conserva el instante del primer cuadro útil.
  private static func hasImage(_ ptr: UnsafePointer<UInt8>, width: Int, height: Int,
                               strideB: Int, nx: Int, ny: Int) -> Bool {
    for row in 0..<ny {
      let y0 = row * height / ny, y1 = (row+1) * height / ny
      for col in 0..<nx {
        let x0 = col * width / nx, x1 = (col+1) * width / nx
        var green = 0
        for y in y0..<y1 {
          for x in x0..<x1 { green += Int(ptr[y*strideB + x*4 + 1]) }
        }
        if green >= 4 * (x1-x0) * (y1-y0) { return true }
      }
    }
    return false
  }

  static func read(_ url: URL, preparingPulp: Bool = false, progress: (Double) -> Void = { _ in }) throws -> Clip {
    do {
      return try autoreleasepool {
        try decode(url, preparingPulp: preparingPulp, probe: true, progress: progress)
      }
    } catch let plan as ReducedPass {
      // El primer lector ya se cerró y desbloqueó su búfer. Mantener solo
      // un decodificador activo, incluso durante la vuelta a la ruta original.
      var last = 0.0
      func advance(_ value: Double) {
        if value > last { last = value; progress(value) }
      }
      try Task.checkCancellation()
      if let clip = try? autoreleasepool(invoking: {
        try decode(url, preparingPulp: true, predicted: plan.count, progress: advance)
      }) {
        return clip
      }
      try Task.checkCancellation()
      return try decode(url, preparingPulp: true, progress: advance)
    }
  }

  // Una pista larga puede superar el presupuesto RGB. Intentar directamente
  // el tamaño de la segunda lectura, pero solo aceptar si el recuento real
  // coincide, no se omitió ningún cuadro y el reloj empieza en cero.
  private struct ReducedPass: Error { let count: Int }

  private static func decode(_ url: URL, preparingPulp: Bool, probe: Bool = false,
                             predicted: Int? = nil, progress: (Double) -> Void) throws -> Clip {
    let asset = AVURLAsset(url: url)
    guard let track = asset.tracks(withMediaType: .video).first else {
      throw Problem(
        "No se encontró una pista de video compatible. Prueba con MOV o MP4 en H.264 o HEVC.")
    }
    let duration = asset.duration.seconds
    guard duration.isFinite, duration > 0, duration <= 90 else {
      throw Problem("Usa un clip de hasta 90 segundos con una sola maniobra.")
    }
    let transform = track.preferredTransform
    let size = track.naturalSize
    let bounds = CGRect(origin: .zero, size: size).applying(transform)
    let aspect = bounds.width / bounds.height
    guard (0.23...4.3).contains(aspect), min(size.width, size.height) >= 64 else {
      throw Problem("Resolución o proporciones incompatibles.")
    }
    let usual = min(1, 320 / max(size.width, size.height))
    let scale = predicted.map { PalmFrames.scale(size, count: $0) } ?? usual
    let originalW = 2 * Int(size.width * scale / 2)
    let originalH = 2 * Int(size.height * scale / 2)
    let rotated = abs(transform.b) > 0.5
    var mapper = FrameMapper(sz: size, orient: transform, w: rotated ? originalH : originalW,
                             h: rotated ? originalW : originalH)
    let opts: [String: Any] = [
      kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
      kCVPixelBufferWidthKey as String: originalW,
      kCVPixelBufferHeightKey as String: originalH,
    ]
    let reader = try AVAssetReader(asset: asset)
    let out = AVAssetReaderTrackOutput(track: track, outputSettings: opts)
    out.alwaysCopiesSampleData = false
    guard reader.canAdd(out) else { throw Problem("No se pudo abrir la pista de video.") }
    reader.add(out)
    guard reader.startReading() else { throw Problem("No se pudo decodificar el archivo.") }
    let nx = Int((12 * size.width / min(size.width, size.height)).rounded())
    let ny = Int((12 * size.height / min(size.width, size.height)).rounded())
    var traces = Array(repeating: [RGB](), count: preparingPulp ? 0 : nx * ny)
    // La cuadrícula fina cubre hasta 36 celdas por lado corto. Se conserva la suma
    // entera de cada celda original para la comparación pareada y el modo general.
    let ratio = duration <= 40 && min(size.width, size.height) * usual > 108 ? 3 : 2
    let fx = nx * ratio
    let fy = ny * ratio
    var fine = Array(repeating: [RGB](), count: preparingPulp ? 0 : fx * fy)
    var frames = [PixelFrame]()
    var cache = preparingPulp && min(originalW, originalH) >= 90
    let sampleLimit = nx * ny + fx * fy
    var times = [Double]()
    var offset = 0.0
    defer { if reader.status == .reading { reader.cancelReading() } }
    let mismatch = Problem("Se necesita la lectura completa de la pista.")
    if predicted != nil && !cache { throw mismatch }
    while let sample = out.copyNextSampleBuffer() {
      if Task.isCancelled { throw CancellationError() }
      let pts = CMSampleBufferGetPresentationTimeStamp(sample).seconds
      guard pts.isFinite else { throw Problem("La pista no tiene tiempos válidos.") }
      if let predicted {
        guard times.count < predicted, times.isEmpty ? pts == 0 : pts - times.last! >= minimumSpacing else {
          throw mismatch
        }
      }
      if times.isEmpty { offset = pts }
      if let prev = times.last, pts - offset - prev < minimumSpacing { continue }
      guard let pb = CMSampleBufferGetImageBuffer(sample) else {
        if predicted != nil { throw mismatch }
        continue
      }
      CVPixelBufferLockBaseAddress(pb, .readOnly)
      defer { CVPixelBufferUnlockBaseAddress(pb, .readOnly) }
      guard let ptr = CVPixelBufferGetBaseAddress(pb)?.assumingMemoryBound(to: UInt8.self) else {
        throw Problem("Fotograma ilegible.")
      }
      let width = CVPixelBufferGetWidth(pb)
      let height = CVPixelBufferGetHeight(pb)
      let strideB = CVPixelBufferGetBytesPerRow(pb)
      if preparingPulp {
        if times.isEmpty && predicted == nil {
          guard hasImage(ptr,width: width,height: height,strideB: strideB,nx: nx,ny: ny) else { continue }
          // El primer negro se comprueba siempre a la resolución original.
          // La frecuencia nominal solo propone un tamaño, nunca fija tiempos.
          if probe, pts == 0, cache, duration <= 40.001 {
            let fps = Double(track.nominalFrameRate)
            // El audio puede continuar después de la última imagen.
            let estimate = (track.timeRange.duration.seconds * fps).rounded()
            // Una ráfaga se submuestrea. La pista puede anticipar ese caso
            // aunque la cadencia media sea baja. Verificar igualmente cada PTS.
            if (15...(1 / minimumSpacing)).contains(fps), track.minFrameDuration.seconds >= minimumSpacing,
               estimate.isFinite, estimate > 32, estimate <= 1 + duration / minimumSpacing,
               PalmFrames.scale(size, count: Int(estimate)) < usual {
              throw ReducedPass(count: Int(estimate))
            }
          }
        }
        // El tamaño definitivo de las tomas largas depende del número real de
        // muestras. Descartar la caché si se requerirá una escala menor.
        if cache && sqrt(Double(PalmFrames.pixelLimit) / Double(times.count+1) /
                         (size.width * size.height)) < scale {
          cache = false
          frames.removeAll(keepingCapacity: false)
        }
        if cache { frames.append(mapper.frame(ptr, row: strideB, width: width, height: height)) }
      } else {
        for row in 0..<ny {
          let y0 = row * height / ny
          let y1 = (row + 1) * height / ny
          for col in 0..<nx {
            let x0 = col * width / nx
            let x1 = (col + 1) * width / nx
            var r = 0
            var g = 0
            var b = 0
            for j in row * ratio..<(row + 1) * ratio {
              let ylo = j * height / fy
              let yhi = (j + 1) * height / fy
              for i in col * ratio..<(col + 1) * ratio {
                let xlo = i * width / fx
                let xhi = (i + 1) * width / fx
                var sr = 0
                var sg = 0
                var sb = 0
                for y in ylo..<yhi {
                  var p = ptr.advanced(by: y * strideB + 4 * xlo)
                  for _ in xlo..<xhi {
                    sb += Int(p[0])
                    sg += Int(p[1])
                    sr += Int(p[2])
                    p += 4
                  }
                }
                r += sr
                g += sg
                b += sb
                let pixels = Double((xhi - xlo) * (yhi - ylo))
                fine[j * fx + i].append(
                  RGB(r: Double(sr) / pixels, g: Double(sg) / pixels, b: Double(sb) / pixels))
              }
            }
            let count = Double((x1 - x0) * (y1 - y0))
            traces[row * nx + col].append(
              RGB(r: Double(r) / count, g: Double(g) / count, b: Double(b) / count))
          }
        }
        if times.isEmpty && traces.allSatisfy({ $0.last!.g < 4 }) {
          for i in traces.indices { traces[i].removeLast() }
          for i in fine.indices { fine[i].removeLast() }
          continue
        }
      }
      guard (times.count + 1) * sampleLimit < 9_000_000 else {
        throw Problem("Demasiados fotogramas para esta resolución. Recorta una única maniobra.")
      }
      times.append(pts - offset)
      if times.count % 15 == 0 { progress(min(0.94, (pts - offset) / duration)) }
    }
    if let predicted, times.count != predicted || frames.count != predicted { throw mismatch }
    guard reader.status == .completed, times.count > 32, times.last! > 2 else {
      throw Problem("Video incompleto o demasiado breve. Verifica el formato y la duración.")
    }
    if preparingPulp {
      let palm = cache ? PalmFrames(url: url, frames: frames) : nil
      return Clip(time: times, traces: [], aspect: aspect, offset: offset, palm: palm)
    }
    func boxes(_ traces: [[RGB]], _ nx: Int, _ ny: Int, native: Bool = false) -> [Trace] {
      let transform = native ? CGAffineTransform.identity : transform
      let bounds = CGRect(origin: .zero, size: size).applying(transform)
      return
        traces.enumerated().map { i, values -> Trace in
          let w = size.width / Double(nx)
          let h = size.height / Double(ny)
          let box = CGRect(x: Double(i % nx) * w, y: Double(i / nx) * h, width: w, height: h)
            .applying(
              transform
            ).standardized
          let rect = CGRect(
            x: (box.minX - bounds.minX) / bounds.width, y: (box.minY - bounds.minY) / bounds.height,
            width: box.width / bounds.width, height: box.height / bounds.height)
          return Trace(rect: rect, rgb: values)
        }
    }
    let fromSensor = CGAffineTransform(
      a: transform.a * size.width / bounds.width, b: transform.b * size.width / bounds.height,
      c: transform.c * size.height / bounds.width, d: transform.d * size.height / bounds.height,
      tx: (transform.tx - bounds.minX) / bounds.width,
      ty: (transform.ty - bounds.minY) / bounds.height)
    let sensor =
      fromSensor.isIdentity
      ? nil
      : SensorGrid(
        traces: boxes(traces, nx, ny, native: true), fine: boxes(fine, fx, fy, native: true),
        aspect: size.width / size.height, display: fromSensor)
    return Clip(
      time: times, traces: boxes(traces, nx, ny), aspect: aspect, offset: offset,
      fine: boxes(fine, fx, fy), sensor: sensor)
  }
}

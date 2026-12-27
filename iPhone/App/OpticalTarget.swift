import AVFoundation
import Foundation

/// Control instrumental de un disco con una señal de inicio. No identifica
/// anatomía ni sustituye la retirada del dedo por el cambio de color.
final class OpticalTarget: CaptureLab.Probe, @unchecked Sendable {
  struct Position: Sendable {
    let x, y, radius: Double
    func distance(_ p: Position) -> Double { hypot(x - p.x, y - p.y) }
  }

  struct Frame: Sendable {
    let position: Position
    let light: Bool
    let contrast: [Double]
    let white: Double
  }

  struct Reading: Sendable {
    let start: Double
    let t90, rawT90, amplitude, excursion, spread: Double
    let zones: Int
  }

  enum Rejection: String, Error, Sendable {
    case marker = "Falta la señal de inicio del patrón"
    case short = "Faltan referencias o tiempo de observación"
    case tracking = "Se perdió el centro o cambió la escala"
    case cadence = "Hay un salto temporal"
    case contrast = "Contraste insuficiente o referencia inestable"
    case recovery = "Sin cruce sostenido del 90 %"
    case disagreement = "Las zonas no coinciden"
  }

  typealias Outcome = Result<Reading, Rejection>

  struct Comparison: Sendable {
    let direct, movie: Outcome
    let paired, total: Int
    let centerShift: Double?
    let temporalError: Double?
    let difference: Double?
  }

  struct Track {
    var frames: [(time: Double, frame: Frame?)] = []
    mutating func record(_ image: CVPixelBuffer, at time: Double) {
      let frame = OpticalTarget.inspect(image, near: frames.last?.frame?.position)
      frames.append((time,frame))
    }
  }

  // La captura, sealSource y la decodificación se suceden sin solaparse.
  private var direct = Track()
  private var movie = Track()
  private var original: Outcome?

  func record(_ image: CVPixelBuffer, at time: Double, decoded: Bool) {
    if decoded { movie.record(image,at:time) }
    else { direct.record(image,at:time) }
  }

  func sealSource() {
    original = Self.measure(direct)
  }

  // Invocar sólo tras la validación estricta de dimensiones y PTS de CaptureLab.
  func result() -> Comparison {
    let from = original ?? .failure(.short), to = Self.measure(movie, decoded: true)
    var pairs = 0, separation = 0.0, chroma = 0.0
    for (a,b) in zip(direct.frames,movie.frames) {
      guard let p = a.frame, let q = b.frame else { continue }
      separation = max(separation, p.position.distance(q.position))
      for (x,y) in zip(p.contrast,q.contrast) { chroma += abs(x-y) }
      pairs += 1
    }
    var difference: Double?
    if case .success(let a) = from, case .success(let b) = to,
       abs(a.start-b.start) < 0.04, separation <= 4 {
      difference = b.t90-a.t90
    }
    return Comparison(direct:from,movie:to,paired:pairs,total:direct.frames.count,
                      centerShift:pairs == 0 ? nil : separation,
                      temporalError:pairs == 0 ? nil : chroma/Double(pairs*12),difference:difference)
  }

  private static let directions = (0..<12).map { i in
    let angle = Double(i)*Double.pi/6
    return (cos(angle), sin(angle))
  }

  /// Anillo oscuro sobre fondo claro. Los doce sectores y las referencias
  /// externas se vuelven a localizar en cada imagen de cada rama.
  static func inspect(_ image: CVPixelBuffer, near old: Position?) -> Frame? {
    guard CVPixelBufferGetPixelFormatType(image) == kCVPixelFormatType_32BGRA,
          CVPixelBufferLockBaseAddress(image,.readOnly) == kCVReturnSuccess else { return nil }
    defer { CVPixelBufferUnlockBaseAddress(image,.readOnly) }
    let w = CVPixelBufferGetWidth(image), h = CVPixelBufferGetHeight(image)
    let stride = CVPixelBufferGetBytesPerRow(image), side = min(w,h)
    guard side >= 240, stride >= 4*w,
          let base = CVPixelBufferGetBaseAddress(image)?.assumingMemoryBound(to:UInt8.self) else { return nil }

    func intensity(_ x: Int, _ y: Int) -> Int {
      guard x >= 0, x < w, y >= 0, y < h else { return -1 }
      let p = base.advanced(by:y*stride+4*x)
      return (Int(p[0])+2*Int(p[1])+Int(p[2]))/4
    }

    // Buscar el borde exterior después de cruzar la banda oscura. Ignorar
    // el pequeño punto negro central, que pasa a blanco en el inicio.
    func edge(_ x: Int, _ y: Int, _ dx: Int, _ dy: Int) -> Int? {
      var inside = false, dark = 0
      var candidate: Int?
      for i in 0...side*2/5 {
        let level = intensity(x+i*dx, y+i*dy)
        if level < 0 { break }
        if level < 72 {
          if inside { dark += 1 }
        } else {
          // El punto central también es oscuro. Conservar la última salida
          // al fondo claro en lugar de confundir su borde con el anillo.
          if level > 145 && dark >= max(3, side/75) { candidate = i }
          if dark > 0 && level <= 145 { continue }
          dark = 0
          inside = true
        }
      }
      return candidate
    }

    func locate(_ x0: Int, _ y0: Int) -> Position? {
      var x = x0, y = y0
      guard let l = edge(x,y,-1,0), let r = edge(x,y,1,0) else { return nil }
      x += (r-l)/2
      guard let t = edge(x,y,0,-1), let b = edge(x,y,0,1) else { return nil }
      y += (b-t)/2
      guard let left = edge(x,y,-1,0), let right = edge(x,y,1,0) else { return nil }
      x += (right-left)/2
      let rx = Double(left+right-1)/2, ry = Double(t+b-1)/2
      let radius = (rx+ry)/2
      guard radius >= Double(side)*0.085, radius <= Double(side)*0.27,
            abs(rx-ry) <= 0.10*radius, Double(min(x,w-x,y,h-y)) > radius*1.20+2 else { return nil }
      for (dx,dy) in directions {
        func value(_ scale: Double) -> Int {
          intensity(x+Int((dx*scale*radius).rounded()), y+Int((dy*scale*radius).rounded()))
        }
        guard value(0.52) > 78, value(0.89) < 72, value(1.10) > 145 else { return nil }
      }
      return Position(x:Double(x),y:Double(y),radius:radius)
    }

    var center = old.flatMap { locate(Int($0.x),Int($0.y)) }
    if center == nil {
      let step = side/12
      outer: for j in [0,1,-1] {
        for i in [0,1,-1] {
          if let p = locate(w/2+i*step,h/2+j*step) { center = p; break outer }
        }
      }
    }
    guard let pos = center else { return nil }
    let cue = intensity(Int(pos.x),Int(pos.y))
    guard cue < 70 || cue > 176 else { return nil }
    let d = max(1,Int(pos.radius*0.02))
    func patch(_ dx: Double, _ dy: Double, _ scale: Double) -> (Double,Double) {
      let cx = Int((pos.x+pos.radius*scale*dx).rounded())
      let cy = Int((pos.y+pos.radius*scale*dy).rounded())
      var sum = 0, brightness = 0
      for j in -2...2 {
        for i in -2...2 {
          let x = cx+d*i, y = cy+d*j
          let p = base.advanced(by:y*stride+4*x)
          sum += Int(p[2])-Int(p[1])
          brightness += intensity(x,y)
        }
      }
      return (Double(sum)/25,Double(brightness)/25)
    }
    let cueMean = patch(0,0,0).1
    guard cue < 70 ? cueMean < 72 : cueMean > 175 else { return nil }
    var contrast: [Double] = [], light = 0.0
    for (i,dir) in directions.enumerated() {
      let local = patch(dir.0, dir.1, i%2 == 0 ? 0.35 : 0.59)
      let outside = patch(dir.0,dir.1,1.12)
      guard local.1 > 78, local.1 < 230, outside.1 > 145 else { return nil }
      contrast.append(local.0-outside.0)
      light += outside.1
    }
    return Frame(position:pos,light:cue>176,contrast:contrast,white:light/12)
  }
}

extension OpticalTarget {
  private static func median(_ values: [Double]) -> Double {
    let sorted = values.sorted()
    return (sorted[(values.count-1)/2]+sorted[values.count/2])/2
  }

  // Exclusivo del disco 156, cuya ley exponencial es conocida. En el MOV
  // un escalón del códec cerca del 90 % puede retrasar varios cuadros el
  // cruce. Estimamos la escala con el tramo de mayor pendiente, solo si
  // existe un cruce sostenido y la curva observada respalda esa forma.
  static func scaleOfDisk(times: [Double], values: [Double], crossing: Double) -> Double? {
    guard crossing > 0, times.count == values.count else { return nil }
    var scales = [Double]()
    for (time, value) in zip(times, values)
      where time >= 0.15*crossing && time <= 0.70*crossing && value > 0 && value < 1 {
      scales.append(-time/log10(1-value))
    }
    guard scales.count >= 10 else { return nil }
    let t = median(scales)
    guard t.isFinite, abs(t-crossing) <= 0.18*crossing else { return nil }
    var residuals = [Double]()
    for (time, value) in zip(times, values) where time <= crossing {
      residuals.append(abs(value - (1-pow(10.0,-time/t))))
    }
    guard !residuals.isEmpty, median(residuals) <= 0.032 else { return nil }
    return t
  }

  static func measure(_ track: Track, decoded: Bool = false) -> Outcome {
    let frames = track.frames
    guard let onset = frames.firstIndex(where: { $0.frame?.light == true }),
          onset > 0, let last = frames.last, let cue = frames[onset].frame else { return .failure(.marker) }
    let start = frames[onset].time
    guard start >= 3.3, last.time-start >= 9.97 else { return .failure(.short) }
    var rest = [Frame](), pale = [Frame](), signal = [Frame](), times = [Double]()
    var previous: (Double,Frame)?
    var excursion = 0.0
    for (time,frame) in frames where time >= start-3.3 && time <= start+10 {
      guard let f = frame, f.contrast.count == 12 else { return .failure(.tracking) }
      let t = time-start
      guard (t >= 0) == f.light else { return .failure(.marker) }
      if let (prev,p) = previous {
        guard time > prev, time-prev < 0.051 else { return .failure(.cadence) }
        guard p.position.distance(f.position) <= 0.25*f.position.radius else { return .failure(.tracking) }
      }
      guard abs(f.position.radius/cue.position.radius-1) <= 0.12 else { return .failure(.tracking) }
      guard abs(f.white-cue.white) < 10 else { return .failure(.contrast) }
      previous = (time,f)
      excursion = max(excursion, f.position.distance(cue.position))
      if (-3.2 ... -1.9).contains(t) { rest.append(f) }
      if (-1.25 ... -0.15).contains(t) { pale.append(f) }
      if t >= 0 { signal.append(f); times.append(t) }
    }
    guard rest.count >= 28, pale.count >= 24, signal.count >= 240,
          let end = times.last, end >= 9.94 else { return .failure(.short) }
    var crossings = [Double](), scales = [Double](), amplitudes = [Double]()
    // El patrón de laboratorio tiene una referencia inicial de color conocida.
    // No se aproxima la amplitud a partir del último cuadro del archivo.
    for i in 0..<12 {
      let before = rest.map { $0.contrast[i] }.sorted()
      let base = pale.map { $0.contrast[i] }.sorted()
      let white = median(base), amplitude = median(before)-white
      guard amplitude >= 20, before[before.count-3]-before[2] <= 0.08*amplitude,
            base[base.count-3]-base[2] <= 0.08*amplitude else { continue }
      amplitudes.append(amplitude)
      let raw = signal.map { ($0.contrast[i]-white)/amplitude }
      let values = raw.indices.map { k in
        median(Array(raw[max(0,k-2)...min(raw.count-1,k+2)]))
      }
      guard values[0] < 0.30,
            median(Array(values.suffix(14))) >= 0.915,
            median(Array(values.suffix(14))) <= 1.12 else { continue }
      // Una transición instantánea o un flash seguido de una meseta no
      // demuestran una curva del patrón. Exigir una fase intermedia.
      guard values.filter({ $0 > 0.2 && $0 < 0.8 }).count >= 5 else { continue }
      var runningPeak = 0.0, backtrack = 0.0
      for value in values {
        runningPeak = max(runningPeak,value)
        backtrack = max(backtrack,runningPeak-value)
      }
      guard backtrack <= 0.09 else { continue }
      for k in 1..<values.count where values[k-1] < 0.9 && values[k] >= 0.9 {
        guard end-times[k] >= 0.32 else { break }
        let after = values[k...]
        guard after.allSatisfy({ $0 >= 0.88 }), median(Array(after.prefix(10))) >= 0.90 else { continue }
        let f = (0.9-values[k-1])/(values[k]-values[k-1])
        let crossing = times[k-1]+f*(times[k]-times[k-1])
        crossings.append(crossing)
        if decoded, let t = scaleOfDisk(times:times,values:values,crossing:crossing) {
          scales.append(t)
        }
        break
      }
    }
    guard amplitudes.count >= 10 else { return .failure(.contrast) }
    guard crossings.count >= 10 else { return .failure(.recovery) }
    let sorted = crossings.sorted(), spread = sorted[sorted.count-2]-sorted[1]
    guard spread <= 0.42 else { return .failure(.disagreement) }
    let raw = median(sorted)
    let fits = scales.sorted()
    // Conservar el cruce observado cuando las dos estimaciones ya coinciden
    // dentro del 5 %. Una corrección pequeña empeoró los doce patrones del Mac.
    let compatible = fits.count >= 10 && fits[fits.count-2]-fits[1] <= 0.42
      && abs(median(fits)-raw) > 0.05*raw
    return .success(Reading(start:start,t90:compatible ? median(fits) : raw,rawT90:raw,amplitude:median(amplitudes),
                            excursion:excursion,spread:spread,zones:sorted.count))
  }
}

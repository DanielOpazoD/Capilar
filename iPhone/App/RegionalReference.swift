import Foundation

/// Instrumentación 268. No estima T90. Solo la baliza alinea los relojes.
/// La declaración de calibración debe estar respaldada fuera de la aplicación.
enum RegionalReference {
  typealias R = RegionalCapture
  enum Failure: String, LocalizedError {
    case format = "Se necesita un JSON del patrón 268, con siete zonas calibradas y su propio reloj."
    case beacon = "No se distinguieron al menos cinco pulsos completos en el cuadro celeste."
    case timing = "Las marcas no coinciden. Comprueba el patrón, la referencia y los relojes."
    case continuity = "Faltan cuadros, hay saltos o la cámara perdió el bloqueo."
    case support = "No hay ventanas suficientes con las siete zonas y la referencia completas."
    var errorDescription: String? { rawValue }
  }

  struct Source: Codable, Sendable {
    struct Row: Codable, Sendable {
      var us: Int64
      var green: [Double]
    }
    var schema, origin: String
    var calibrated: Bool
    var pulseUS: [Int64]
    var frames: [Row]

    // Opcional en 268. Errores absolutos adicionales del instrumento.
    struct Bounds: Codable, Sendable {
      var greenCodes: [Double]
      var timingUS: Int64
    }
    var uncertainty: Bounds? = nil
  }

  struct Clock: Codable, Sendable {
    let directUS, decodedUS, externalUS: [Double]
    let slope, residualUS, sensitivityUS: Double

    func time(_ cameraUS: Double) -> Double {
      externalUS[0] + slope * (cameraUS - directUS[0])
    }
  }

  struct Metric: Codable, Sendable {
    let region: String
    let directError, decodedError, codecError, clockSensitivity: Double
  }

  struct Result: Codable, Sendable {
    let origin: String
    let clock: Clock
    let windows: Int
    let metrics: [Metric]
  }

  // Cada subida está entre dos exposiciones. La anchura de pulso y el
  // reposo inicial y final evitan usar un destello aislado como marca.
  static func pulses(_ frames: [R.Frame]) throws -> [Double] {
    let signal = frames.compactMap(\.beaconGreen)
    guard signal.count == frames.count,
          signal.allSatisfy({ $0.isFinite && (2...253).contains($0) }),
          let lo = signal.min(), let hi = signal.max(), hi-lo >= 60 else { throw Failure.beacon }
    let threshold = (hi+lo)/2
    var high = false
    var result: [Double] = []
    var last = 0
    for i in signal.indices {
      let up = signal[i] > threshold
      if up == high { continue }
      guard i-last >= 3 else { throw Failure.beacon }
      if up {
        result.append((Double(frames[i].us) + Double(frames[i-1].us))/2)
      } else if !(80_000...400_000).contains(frames[i].us-frames[last].us) {
        throw Failure.beacon
      }
      last = i
      high = up
    }
    guard !high, signal.count-last >= 3, (5...32).contains(result.count) else {
      throw Failure.beacon
    }
    return result
  }

  static func align(_ report:R.Report, _ source:Source) throws -> Clock {
    try align(report,pulseUS:source.pulseUS)
  }

  static func align(_ report:R.Report, pulseUS:[Int64]) throws -> Clock {
    guard report.cameraDrops == 0, report.gaps == 0, report.unlocked == 0,
          report.direct.first?.us == 0, report.direct.count == report.decoded.count,
          report.direct.count >= 2 else { throw Failure.continuity }
    let a = try pulses(report.direct)
    let b = try pulses(report.decoded)
    let e = pulseUS.map(Double.init)
    guard e.count == a.count, b.count == e.count,
          e.allSatisfy({ (0...120_000_000).contains($0) }),
          zip(a,b).allSatisfy({ abs($0-$1) <= 4_000 }) else { throw Failure.timing }
    let gaps = zip(e.dropFirst(),e).map { $0-$1 }
    guard let small = gaps.min(), let large = gaps.max(), small >= 450_000,
          large-small >= 180_000, e.last! - e[0] >= 3_000_000 else { throw Failure.timing }
    // Solo los dos extremos ajustan el reloj. Todas las marcas interiores
    // son comprobaciones independientes del ajuste y de los colores del dedo.
    let slope = (e.last! - e[0])/(a.last! - a[0])
    let residual = a.indices.map { abs(e[$0] - (e[0]+slope*(a[$0]-a[0]))) }.max()!
    let maxGap = zip(report.direct.dropFirst(),report.direct).map { Double($0.us-$1.us) }.max()!
    guard (0.98...1.02).contains(slope), residual <= maxGap*1.02 else { throw Failure.timing }
    // Ensayo de sensibilidad, sin atribuirle una cobertura estadística.
    return Clock(directUS:a, decodedUS:b, externalUS:e, slope:slope, residualUS:residual,
                 sensitivityUS:max(33_334,maxGap))
  }

  static func read(_ url: URL) throws -> Data {
    let handle = try FileHandle(forReadingFrom:url)
    defer { try? handle.close() }
    guard let data = try handle.read(upToCount:8_000_001), data.count <= 8_000_000 else {
      throw Failure.format
    }
    return data
  }

  static func validate(_ source:Source) throws {
    if source.schema == "capilar-clock-268" {
      guard source.origin == "display", !source.calibrated, source.frames.isEmpty, source.uncertainty == nil
      else { throw Failure.format }
      return
    }
    guard source.schema == "capilar-green-268", source.calibrated,
          ["instrument","synthetic"].contains(source.origin),
          (2...30_000).contains(source.frames.count) else { throw Failure.format }
    if let u = source.uncertainty {
      guard u.greenCodes.count == 7, u.greenCodes.allSatisfy({ $0.isFinite && $0 >= 0 }),
            (0...250_000).contains(u.timingUS) else { throw Failure.format }
    }
    var last: Int64?
    for row in source.frames {
      guard (0...120_000_000).contains(row.us), row.green.count == 7,
            row.green.allSatisfy({ (2...253).contains($0) }) else { throw Failure.format }
      if let u = source.uncertainty {
        guard zip(row.green,u.greenCodes).allSatisfy({ $0 > $1 && $0+$1 <= 255 }) else {
          throw Failure.format
        }
      }
      if let last, !(1...8_000).contains(row.us-last) { throw Failure.continuity }
      last = row.us
    }
    guard let first = source.pulseUS.first, let final = source.pulseUS.last,
          source.frames[0].us <= first, source.frames.last!.us >= final else { throw Failure.timing }
  }

  // Interpolar el verde y luego calcular los contrastes. Nunca extrapolar.
  static func reference(_ frames:[Source.Row], _ t:Double) throws -> [Double] {
    guard Double(frames[0].us) <= t, Double(frames.last!.us) >= t else { throw Failure.support }
    var i = 0, j = frames.count-1
    while j-i > 1 {
      let k = (i+j)/2
      if Double(frames[k].us) <= t { i=k } else { j=k }
    }
    let w = (t-Double(frames[i].us))/Double(frames[j].us-frames[i].us)
    return contrasts(zip(frames[i].green,frames[j].green).map { $0 + w*($1-$0) })
  }

  static let names = ["center","ring","centerRing","nearFar"]
  static func contrasts(_ g:[Double]) -> [Double] {
    let ring = g[1...4].sorted()
    let r = (ring[1]+ring[2])/2
    return [g[0],r,g[0]/r,g[5]/g[6]].map { 2.2*log($0) }
  }

  static func reviewed(_ input:R.Report) throws -> R.Report {
    guard input.version == 256, input.width == 1080, input.height == 1920,
          input.pixelsPerRegion == 1521, input.regions.count == R.regions.count,
          zip(input.regions,R.regions).allSatisfy({ $0.name == $1.name && $0.dx == $1.dx && $0.dy == $1.dy }),
          input.cameraDrops >= 0 else { throw Failure.format }
    for frame in input.direct + input.decoded {
      guard frame.colors.count == 7,
            frame.colors.allSatisfy({ (0...255).contains($0.g) && (0...1521).contains($0.redHigh) &&
              (0...1521).contains($0.greenHigh) && (0...1521).contains($0.greenLow) }) else {
        throw Failure.format
      }
    }
    // Recalcular las marcas de calidad al leer un archivo en vez de confiar
    // en el resumen que acompaña a los datos.
    return try R.compare(input.direct,input.decoded,width:1080,height:1920,
                         bitrate:input.bitrate,drops:input.cameraDrops)
  }

  static func compare(_ input:R.Report, _ source:Source) throws -> Result {
    try validate(source)
    let report = try reviewed(input)
    let clock = try align(report,source)
    if source.schema == "capilar-clock-268" {
      return Result(origin:"display",clock:clock,windows:0,metrics:[])
    }
    var sums = Array(repeating:Array(repeating:0.0,count:4),count:names.count)
    var windows = 0
    typealias Sample = (us:Int64, values:[[Double]])
    var buffer: [Sample] = []
    for (a,b) in zip(report.direct, report.decoded) {
      let us = Double(a.us)
      guard us-clock.sensitivityUS >= clock.directUS[0],
            us+clock.sensitivityUS <= clock.directUS.last!,
            (a.colors+b.colors).allSatisfy({ $0.usable(report.pixelsPerRegion) }) else {
        buffer.removeAll(keepingCapacity:true)
        continue
      }
      let v = [contrasts(a.colors.map(\.g)), contrasts(b.colors.map(\.g)),
               try reference(source.frames,clock.time(us)),
               try reference(source.frames,clock.time(us-clock.sensitivityUS)),
               try reference(source.frames,clock.time(us+clock.sensitivityUS))]
      buffer.removeAll { a.us-$0.us > 275_000 }
      defer { buffer.append((a.us,v)) }
      let previous = buffer.min { abs(a.us-$0.us-250_000) < abs(a.us-$1.us-250_000) }
      guard let prev = previous, a.us-prev.us >= 225_000 else { continue }
      windows += 1
      for k in names.indices {
        let d = v.indices.map { v[$0][k] - prev.values[$0][k] }
        sums[k][0] += abs(d[0]-d[2])
        sums[k][1] += abs(d[1]-d[2])
        sums[k][2] += abs(d[0]-d[1])
        sums[k][3] += max(abs(d[3]-d[2]),abs(d[4]-d[2]))
      }
    }
    guard windows >= 20 else { throw Failure.support }
    let metrics = names.indices.map { i in
      let x = sums[i].map { $0/Double(windows) }
      return Metric(region:names[i],directError:x[0],decodedError:x[1],
                    codecError:x[2],clockSensitivity:x[3])
    }
    return Result(origin:source.origin,clock:clock,windows:windows,metrics:metrics)
  }
}

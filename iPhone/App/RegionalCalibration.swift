import Foundation

/// Banco óptico 286. Solo el ensayo escalonado estima los parámetros.
/// Los tiempos y las tres vías se comparan sin modificar el informe original.
enum RegionalCalibration {
  typealias R=RegionalCapture
  typealias V=RegionalReference
  typealias P=RegionalPhotometer
  enum Failure:String, LocalizedError {
    case train = "Usa una escalera independiente de 20 niveles estables, alternados y distintos."
    case witness = "Faltan cinco testigos coherentes o la ganancia está fuera de rango."
    case reuse = "Se necesitan dos tomas distintas con pulsos interiores diferentes y el mismo tipo de fuente."
    case range = "El centro salió del intervalo de calibración. No se extrapola."
    case files = "Selecciona juntos el par 256 y el JSON del fotodiodo de la escalera."
    var errorDescription:String? { rawValue }
  }
  struct Stage:Codable, Sendable {
    let crossing:P.Crossing
    let delay:P.Delay?
    let edgeMAE:Double?
    let losses:Int
  }
  struct Summary:Codable, Sendable {
    let schema,origin,state:String
    let interpolationFloor:Double
    let reference:P.Crossing
    let frames,windows:Int
    let direct:Stage
    let witnesses,calibrated:Stage?
  }
  struct Knot:Sendable {
    let code,light:Double
  }
  struct Profile:Sendable {
    let origin:String
    let targets:[Double]
    let pulses:[Int64]
    let knots:[Knot]
    let floor:Double
  }
  struct Clock {
    let pulses:[Int64]
    let trigger,step:Double
    let sync:V.Clock
    init(_ pair:R.Report,_ src:P.Source) throws {
      let (p,t,s)=try P.marks(src)
      pulses=p
      trigger=t
      step=s
      sync=try V.align(pair,pulseUS:p)
    }
    func time(_ us:Int64) -> Double { (sync.time(Double(us))-trigger)/1e6 }
  }

  // Mediana de pendientes para reducir el efecto de un testigo tapado.
  // El centro nunca vota en el ajuste común de cada cuadro.
  static func corrected(_ frame:R.Frame,_ targets:[Double]) throws -> Double {
    guard targets.count==6,frame.colors.count==7,
          frame.colors[0].usable(1521) else { throw Failure.witness }
    let valid=(0..<6).filter { frame.colors[$0+1].usable(1521) }
    guard valid.count>=5 else { throw Failure.witness }
    let v=frame.colors.dropFirst().map(\.g)
    var slopes=[Double]()
    for i in valid {
      for j in valid where i<j && abs(targets[j]-targets[i])>=18 && abs(v[j]-v[i])>1 {
        slopes.append((targets[j]-targets[i])/(v[j]-v[i]))
      }
    }
    guard !slopes.isEmpty else { throw Failure.witness }
    let slope=P.median(slopes)
    let bias=P.median(valid.map { targets[$0]-slope*v[$0] })
    let keep=valid.filter { abs(slope*v[$0]+bias-targets[$0])<=0.8 }
    guard keep.count>=5 else { throw Failure.witness }
    let x=keep.reduce(0.0){ $0+v[$1] }/Double(keep.count)
    let y=keep.reduce(0.0){ $0+targets[$1] }/Double(keep.count)
    var xy=0.0,xx=0.0
    for i in keep {
      xy+=(v[i]-x)*(targets[i]-y)
      xx+=(v[i]-x)*(v[i]-x)
    }
    guard xx>1, (0.90...1.10).contains(xy/xx) else { throw Failure.witness }
    return y+(frame.colors[0].g-x)*xy/xx
  }

  static func equivalent(_ value:Double,_ knots:[Knot]) throws -> Double {
    guard let lo=knots.first, let hi=knots.last, (lo.code...hi.code).contains(value),
          let k=knots.firstIndex(where: { $0.code>=value }) else { throw Failure.range }
    if k==0 { return 135*exp(lo.light/2.2) }
    let a=knots[k-1], b=knots[k]
    return 135*exp((a.light+(b.light-a.light)*(value-a.code)/(b.code-a.code))/2.2)
  }

  static func fit(_ pair:R.Report,_ src:P.Source) throws -> Profile {
    _ = try P.compare(pair,src)
    let clock=try Clock(pair,src)
    let frames=pair.direct.filter { (0...10).contains(clock.time($0.us)) }
    guard frames.count>=180,
          frames.allSatisfy({ $0.colors.allSatisfy { $0.usable(1521) } }) else { throw Failure.train }
    let targets=(1...6).map { i in P.median(frames.map { $0.colors[i].g }) }
    let sorted=targets.sorted()
    guard sorted[5]-sorted[0]>=70,
          zip(sorted.dropFirst(),sorted).allSatisfy({ $0-$1>=10 }) else { throw Failure.train }

    var levels=[Knot]()
    for j in 0..<20 {
      let start=Double(j)/2+0.1
      let cut=start...(start+0.3)
      let camera=try frames.filter { cut.contains(clock.time($0.us)) }.map { try corrected($0,targets) }
      let light=src.rows.filter { cut.contains((Double($0.us)-clock.trigger)/1e6) }
                        .map { $0.counts-src.dark }
      guard camera.count>=6,light.count>=30,
            camera.max()!-camera.min()!<0.8, light.max()!-light.min()!<=4*src.countError
      else { throw Failure.train }
      levels.append(Knot(code:P.median(camera),light:log(P.median(light))))
    }
    let steps=zip(levels.dropFirst(),levels).map { $0.code-$1.code }
    let turns=zip(steps.dropFirst(),steps).filter { $0*$1<0 }
    let offset=P.median(levels.map(\.light))
    let knots=levels.sorted { $0.code<$1.code }.map { Knot(code:$0.code,light:$0.light-offset) }
    guard turns.count>=8,knots.last!.code-knots.first!.code>=12,
          zip(knots.dropFirst(),knots).allSatisfy({ $0.code-$1.code>0.15 && $0.light>$1.light }),
          knots.allSatisfy({ abs($0.light)<3 }) else { throw Failure.train }
    var errors=[Double]()
    for i in 1..<19 {
      var rest=knots
      let actual=rest.remove(at:i)
      let pred=try equivalent(actual.code,rest)
      errors.append(abs(pred-135*exp(actual.light/2.2)))
    }
    let floor=max(0.05,errors.sorted()[Int(ceil(0.95*Double(errors.count)))-1])
    return Profile(origin:src.origin,targets:targets,pulses:clock.pulses,knots:knots,floor:floor)
  }

  /// Evita reutilizar la calibración como prueba y confundir el origen.
  /// El patrón no acredita por sí solo la identidad física del instrumento.
  static func separate(_ profile:Profile,_ clock:Clock,_ origin:String) throws {
    guard profile.origin==origin else { throw Failure.reuse }
    func gaps(_ p:[Int64]) -> [Int64] { zip(p.dropFirst(),p).map(-) }
    let a=gaps(profile.pulses), b=gaps(clock.pulses)
    guard a.count != b.count || zip(a,b).filter({ abs($0-$1)>=70_000 }).count>=3
    else { throw Failure.reuse }
  }

  /// Esta función no recibe la intensidad de la referencia de verificación.
  static func traces(_ frames:[R.Frame],_ profile:Profile,_ clock:Clock,
                     _ radius:Double) throws -> (P.Trace,P.Trace) {
    var fixed=[P.Raw](), mapped=[P.Raw]()
    for f in frames {
      let t=clock.time(f.us)
      guard (-1.9...10.06).contains(t) else { continue }
      let g=try corrected(f,profile.targets)
      let code=try equivalent(g,profile.knots)
      fixed.append(P.Raw(t:t,value:g))
      mapped.append(P.Raw(t:t,value:code))
    }
    return try (P.Trace(fixed,gamma:2.2,radius:nil,clockRadius:radius),
                P.Trace(mapped,gamma:2.2,radius:nil,clockRadius:radius,cameraFloor:profile.floor))
  }

  static func verify(_ profile:Profile,_ report:R.Report,_ source:P.Source) throws -> Summary {
    let base=try P.compare(report,source)
    let clock=try Clock(report,source)
    try separate(profile,clock,source.origin)
    let direct=Stage(crossing:base.direct,delay:base.directDelay,edgeMAE:base.edge.directMAE,
                     losses:base.edge.lostDirect)
    func output(_ state:String,_ a:Stage?=nil,_ b:Stage?=nil) -> Summary {
      Summary(schema:"capilar-verify-286",origin:source.origin,state:state,
              interpolationFloor:P.rounded(profile.floor),reference:base.reference,
              frames:base.edge.frames,windows:base.edge.windows,direct:direct,
              witnesses:a,calibrated:b)
    }
    let extRadius=clock.step+Double(source.timingUS)
    let radius=(extRadius+clock.step+clock.sync.sensitivityUS*clock.sync.slope)/1e6
    let fixed:P.Trace, mapped:P.Trace
    do { (fixed,mapped)=try traces(report.direct,profile,clock,radius) }
    catch Failure.witness { return output("witness") }
    catch Failure.range { return output("range") }
    catch P.Failure.scale { return output("scale") }
    let samples=source.rows.map { P.Raw(t:(Double($0.us)-clock.trigger)/1e6,value:$0.counts-source.dark) }
    let ref=try P.Trace(samples,gamma:1,radius:source.countError,clockRadius:extRadius/1e6)
    guard ref.polarity==fixed.polarity, fixed.polarity==mapped.polarity else { return output("scale") }
    func scored(_ trace:P.Trace) -> Stage {
      let c=trace.crossing()
      let edge=P.edge(ref,trace,trace)
      return Stage(crossing:c,delay:P.delay(c,base.reference),edgeMAE:edge.directMAE,
                   losses:edge.lostDirect)
    }
    return output("compared",scored(fixed),scored(mapped))
  }
}

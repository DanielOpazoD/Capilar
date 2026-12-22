import Foundation

/// Banco de luz, exclusivamente para estímulos preparados. La cámara no elige
/// el origen, la escala temporal ni el final de la referencia independiente.
enum RegionalPhotometer {
  typealias R = RegionalCapture
  typealias V = RegionalReference

  struct Source: Codable, Sendable {
    struct Row: Codable, Sendable {
      var us:Int64
      var counts, beacon:Double
      var trigger:Bool
    }
    var schema, origin:String
    var independent:Bool
    var dark, countError:Double
    var timingUS:Int64
    var rows:[Row]
  }
  struct Crossing: Codable, Sendable {
    let state:String
    let nominalMS, earliestMS, latestMS:Double?
  }
  struct Delay: Codable, Sendable {
    let nominalMS, minimumMS, maximumMS:Double
  }
  struct Edge: Codable, Sendable {
    let frames, windows, lostDirect, lostDecoded, lostAfterEncoding:Int
    let directMAE, decodedMAE, codecMAE:Double?
  }
  struct Summary: Codable, Sendable {
    let schema, origin:String
    let pulses:Int
    let maxResidualMS:Double
    let reference, direct, decoded:Crossing
    let directDelay, decodedDelay:Delay?
    let directContrast, decodedContrast:Double
    let edge:Edge
  }
  enum Failure: String, LocalizedError {
    case source = "Comprueba el formato 280, las cotas y la continuidad del registro del fotodiodo."
    case trigger = "El disparo debe subir una única vez y mantenerse hasta el final."
    case span = "Faltan las dos anclas previas, los 10 s posteriores o hay recorte en el centro."
    case early = "La luz cambió antes del disparo. Verifica el canal de disparo y los niveles previos."
    case scale = "Los dos niveles previos no permiten delimitar un contraste estable."
    var errorDescription:String? { rawValue }
  }

  static func rounded(_ x:Double) -> Double { (x*1e5).rounded()/1e5 }
  static func median(_ values:[Double]) -> Double {
    let a = values.sorted()
    return (a[(a.count-1)/2]+a[a.count/2])/2
  }
  struct Raw {
    let t, value:Double
  }
  struct Reading {
    let t, y, low, high:Double
  }
  struct Trace {
    let span, polarity:Double
    let points:[Reading]
    let clockRadius:Double

    init(_ raw:[Raw], gamma:Double, radius:Double?, clockRadius:Double, cameraFloor:Double=0.05) throws {
      self.clockRadius=clockRadius
      func anchor(_ start:Double) throws -> (Double,Double) {
        let a = raw.filter { $0.t>=start && $0.t<=start+0.5 }.map(\.value)
        guard a.count>=10 else { throw Failure.span }
        let m = median(a)
        return (m, max(abs(m-a.min()!),abs(a.max()!-m)))
      }
      let (end,e) = try anchor(-1.85)
      let (base,b) = try anchor(-0.8)
      // El instrumento aporta una cota por muestra. Para la cámara se
      // ensaya la excursión observada con un mínimo de 0,05 códigos.
      let noise = max(radius ?? cameraFloor,e,b)
      if let radius {
        // El patrón óptico se mantiene en el nivel inicial hasta la
        // subida de la línea eléctrica. Evita cronometrar una curva en curso.
        let hold = raw.filter { $0.t >= -0.25 && $0.t < -clockRadius }
        guard hold.count >= 10, hold.allSatisfy({ abs($0.value-base) <= 2*noise }) else {
          throw Failure.early
        }
        guard max(e,b)<=2*radius else { throw Failure.scale }
      }
      guard min(end,base)>noise, abs(end-base)>2*noise,
            end != base, raw.allSatisfy({ $0.value>noise }) else { throw Failure.scale }
      let sign = end>base ? 1.0 : -1.0
      func transform(_ x:Double) -> Double { sign*gamma*log(x) }
      let p = transform(base), q = transform(end)
      let a = transform(base-sign*noise), c = transform(end-sign*noise)
      let d = transform(base+sign*noise), f = transform(end+sign*noise)
      guard c>d, q-p>1e-6 else { throw Failure.scale }
      polarity=sign
      span=q-p
      points = raw.filter { $0.t>=0 && $0.t<=10 }.map {
        let x = $0.value
        // El signo de los dos márgenes es el del cruce en el peor y
        // mejor extremo de las anclas. No se interpreta fuera de ese test.
        return Reading(t:$0.t,y:(transform(x)-p)/(q-p),
                       low:transform(x-sign*noise)-(0.1*d+0.9*f),
                       high:transform(x+sign*noise)-(0.1*a+0.9*c))
      }
      guard let head=points.first, let tail=points.last,
            head.t<=0.055, tail.t>=9.945 else { throw Failure.span }
    }

    func crossing() -> Crossing {
      func start(_ test:(Reading)->Bool) -> Int? {
        var first:Int?
        for (i,p) in points.enumerated() {
          if !test(p) { first=nil; continue }
          if let first {
            if p.t-points[first].t >= 0.2-1e-9 { return first }
          } else { first=i }
        }
        return nil
      }
      let nominal=start { $0.y>=0.9 }
      let certain=start { $0.low>=0 }
      let possible=start { $0.high>=0 }
      let back = nominal.flatMap { i in start { $0.t>points[i].t && $0.high<0 } }
      let state = back != nil ? "recross" : certain != nil && nominal != nil ? "sustained" :
        possible == nil ? "below" : "uncertain"
      let first = possible.map { max(0,points[max(0,$0-1)].t-clockRadius) }
      let last = certain.map { points[$0].t+clockRadius }
      return Crossing(state:state,nominalMS:nominal.map { rounded(1000*points[$0].t) },
        earliestMS:first.map { rounded(1000*$0) },latestMS:last.map { rounded(1000*$0) })
    }
  }

  static func delay(_ x:Crossing, _ r:Crossing) -> Delay? {
    guard x.state=="sustained", r.state=="sustained",
          let xn=x.nominalMS, let xl=x.earliestMS, let xh=x.latestMS,
          let rn=r.nominalMS, let rl=r.earliestMS, let rh=r.latestMS else { return nil }
    return Delay(nominalMS:rounded(xn-rn),minimumMS:rounded(xl-rh),maximumMS:rounded(xh-rl))
  }

  /// La referencia elige las ventanas de borde incluso si la cámara no cruza.
  static func edge(_ r:Trace,_ a:Trace,_ b:Trace) -> Edge {
    var errors=[0.0,0.0,0.0]
    var n=0, w=0, lostA=0, lostB=0, damaged=0
    var j=0, k=0
    var baseline:[Double]=[]
    for i in a.points.indices {
      let x=a.points[i], y=b.points[i]
      while j+1<r.points.count && r.points[j+1].t < x.t { j+=1 }
      guard j+1<r.points.count, r.points[j].t <= x.t else { baseline.append(.nan); continue }
      let u=r.points[j], v=r.points[j+1]
      let p=u.y+(v.y-u.y)*(x.t-u.t)/(v.t-u.t)
      baseline.append(p)
      guard (0.85...0.95).contains(p) else { continue }
      errors[0]+=abs(x.y-p)
      errors[1]+=abs(y.y-p)
      errors[2]+=abs(x.y-y.y)
      n+=1
      while k+1<i && abs(x.t-a.points[k+1].t-0.25)<abs(x.t-a.points[k].t-0.25) { k+=1 }
      guard abs(x.t-a.points[k].t-0.25)<=0.025 else { continue }
      let expected=p-baseline[k]
      guard expected>=0.005 else { continue }
      w+=1
      let weakA=x.y-a.points[k].y < 0.75*expected
      let weakB=y.y-b.points[k].y < 0.75*expected
      if weakA { lostA+=1 }
      if weakB { lostB+=1 }
      if weakB && !weakA { damaged+=1 }
    }
    func mae(_ i:Int) -> Double? { n==0 ? nil : rounded(100*errors[i]/Double(n)) }
    return Edge(frames:n,windows:w,lostDirect:lostA,lostDecoded:lostB,lostAfterEncoding:damaged,
                directMAE:mae(0),decodedMAE:mae(1),codecMAE:mae(2))
  }

  /// Las subidas se extraen de un canal de baliza óptica independiente.
  /// El disparo eléctrico se obtiene de un tercer canal del mismo registrador.
  static func marks(_ s:Source) throws -> ([Int64],Double,Double) {
    guard s.schema=="capilar-photodiode-280", ["instrument","synthetic"].contains(s.origin),
          s.independent,(0...250_000).contains(s.timingUS),
          (0...1e9).contains(s.dark), (0...1e9).contains(s.countError), s.countError>0,
          (2...60_000).contains(s.rows.count), !s.rows[0].trigger,
          s.rows.allSatisfy({ (0...120_000_000).contains($0.us) &&
            (0...1e9).contains($0.counts) && $0.counts>s.dark+s.countError &&
            (0...1e9).contains($0.beacon) }) else { throw Failure.source }
    let beacons=s.rows.map(\.beacon)
    let hi=beacons.max()!, lo=beacons.min()!
    guard hi-lo>4*s.countError else { throw V.Failure.beacon }
    let threshold=(hi+lo)/2
    var high=false, last=s.rows[0].us
    var pulses:[Int64]=[], start:Double?
    var gap:Int64=0
    guard s.rows[0].beacon<threshold else { throw V.Failure.beacon }
    for (prev,row) in zip(s.rows,s.rows.dropFirst()) {
      let dt=row.us-prev.us
      guard (1...8000).contains(dt) else { throw Failure.source }
      gap=max(gap,dt)
      let middle=prev.us+dt/2
      if row.trigger != prev.trigger {
        guard start==nil, row.trigger else { throw Failure.trigger }
        start=Double(middle)
      }
      let on=row.beacon>threshold
      if on != high {
        if on {
          guard middle-last>=80_000 else { throw V.Failure.beacon }
          pulses.append(middle)
        } else if !(80_000...400_000).contains(middle-last) { throw V.Failure.beacon }
        high=on
        last=middle
      }
    }
    guard let start else { throw Failure.trigger }
    guard !high, s.rows.last!.us-last>=80_000, (5...32).contains(pulses.count)
    else { throw V.Failure.beacon }
    return (pulses,start,Double(gap)/2)
  }

  static func compare(_ input:R.Report, _ source:Source) throws -> Summary {
    let (pulses,trigger,sampling) = try marks(source)
    let report=try V.reviewed(input)
    let clk=try V.align(report,pulseUS:pulses)
    let extRadius=sampling+Double(source.timingUS)
    let camRadius=extRadius+sampling+clk.sensitivityUS*clk.slope
    guard trigger-1_900_000-camRadius>=Double(pulses.first!),
          trigger+10_000_000+camRadius<=Double(pulses.last!) else { throw Failure.span }
    let r=try Trace(source.rows.map { Raw(t:(Double($0.us)-trigger)/1e6,value:$0.counts-source.dark) },
                    gamma:1,radius:source.countError,clockRadius:extRadius/1e6)
    var direct=[Raw](), decoded=[Raw]()
    for (x,y) in zip(report.direct,report.decoded) {
      let t=(clk.time(Double(x.us))-trigger)/1e6
      guard t >= -1.9 && t<=10.06 else { continue }
      guard x.colors[0].usable(1521), y.colors[0].usable(1521) else { throw Failure.span }
      direct.append(Raw(t:t,value:x.colors[0].g))
      decoded.append(Raw(t:t,value:y.colors[0].g))
    }
    let a=try Trace(direct,gamma:2.2,radius:nil,clockRadius:camRadius/1e6)
    let b=try Trace(decoded,gamma:2.2,radius:nil,clockRadius:camRadius/1e6)
    guard r.polarity==a.polarity, a.polarity==b.polarity else { throw Failure.scale }
    let x=r.crossing(), y=a.crossing(), z=b.crossing()
    return Summary(schema:"capilar-delay-280",origin:source.origin,pulses:pulses.count,
                   maxResidualMS:rounded(clk.residualUS/1000),reference:x,direct:y,decoded:z,
                   directDelay:delay(y,x),decodedDelay:delay(z,x),
                   directContrast:rounded(a.span/r.span),decodedContrast:rounded(b.span/r.span),
                   edge:edge(r,a,b))
  }
}

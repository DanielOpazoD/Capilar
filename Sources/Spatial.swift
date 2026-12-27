import Foundation

// Evidencia en una escala común, antes de normalizar cada sector por su pico.
// Las cuatro muestras desplazadas se solapan con los cuadrantes. Sirven para
// comprobar la geometría y no se cuentan como cuatro ensayos independientes.
struct SpatialReview {
  enum State:String {
    case unavailable = "sin_apoyo"
    case regular = "sin_patron"
    case uneven = "desigual"
    case extreme = "extremo"
  }
  let state:State
  let repeated, longest:Double
  let sparse:Bool
  // Tiempo con los cuatro colores inmóviles en el trayecto completo.
  // La fracción exportada sigue refiriéndose a la segunda mitad.
  var heldSeconds=0.0

  static func evaluate(_ t:[Double],_ z:[[Double]],peak:Int,end:Int,amplitude:Double,
                       window:Double,discs:()->[[Double]]?) -> SpatialReview {
    let width=t[end]-t[peak]
    let middle=t[peak]+width/2
    var elapsed=0.0,maximum=0.0,unchanged=0.0,frames=0,held=0.0
    for i in (peak+1)...end {
      let same=z.allSatisfy({abs($0[i]-$0[i-1])<1e-6})
      if same {held+=t[i]-t[i-1]}
      guard t[i]>middle else {continue}
      let dt=t[i]-max(t[i-1],middle)
      frames+=1
      if same {
        elapsed+=dt
        unchanged+=dt
        maximum=max(maximum,elapsed)
      } else {elapsed=0}
    }
    let fraction=min(1,2*unchanged/width)
    let sparse=maximum>max(0.20,0.08*width) || (frames>=8 && fraction>=0.50)
    func result(_ state:State)->SpatialReview {
      SpatialReview(state:state,repeated:fraction,longest:maximum,sparse:sparse,heldSeconds:held)
    }

    let sample=(peak...end).filter{t[$0]>=t[peak]+0.15*width && t[$0]<=t[peak]+0.80*width}
    guard sample.count>=4 else {return result(.unavailable)}
    let tail=(peak..<t.count).filter{t[$0]>=t.last!-window}
    func scaled(_ colors:[Double])->[Double] {
      let y=T90.filter3(Array(colors[peak...]))
      let base=med(tail.map{y[$0-peak]})
      return y.map{($0-base)/amplitude}
    }
    let signals=z.map(scaled)
    var ring:[[Double]]?
    var state=State.regular
    // Dos orientaciones y la diagonal de dos manchas opuestas.
    for (a,b,c,d) in [(0,2,1,3),(0,1,2,3),(0,3,1,2)] {
      func difference(_ x:[[Double]],_ i:Int)->Double {
        (x[a][i]+x[b][i]-x[c][i]-x[d][i])*0.5
      }
      let initial=difference(signals,0)
      guard abs(initial)>=0.25 else {continue}
      let sign=initial>0 ? 1.0 : -1.0
      let indices=sample.map{$0-peak}
      let inner=indices.map{sign*difference(signals,$0)}
      let mean=inner.reduce(0,+)/Double(inner.count)
      guard mean>=0.15 else {continue}
      if ring==nil {ring=discs()?.map(scaled)}
      guard let check=ring else {return result(.unavailable)}
      guard sign*difference(check,0)>=0.30 else {continue}
      let outer=indices.map{sign*difference(check,$0)}
      let lateral=outer.reduce(0,+)/Double(outer.count)
      let agreement=zip(inner,outer).filter{$0>0.12 && $1>0.15}.count
      guard lateral>=0.20,4*agreement>=3*indices.count else {continue}
      state = .uneven
      guard abs(initial)>=0.40,mean>=0.25,lateral>=0.30 else {continue}
      // Una distribución irregular del contraste con ritmos iguales puede
      // ser auténtica. Exigir además un desacuerdo en la evolución relativa.
      let l=max(0.33,(check[a][0]+check[b][0])*0.5)
      let r=max(0.33,(check[c][0]+check[d][0])*0.5)
      var diff=0.0
      for i in indices {
        diff+=0.5*((check[a][i]+check[b][i])/l-(check[c][i]+check[d][i])/r)
      }
      if abs(diff)>0.10*Double(indices.count) {return result(.extreme)}
    }
    return result(state)
  }
}

// Pruebas de apoyo para una segunda lectura. Ninguna de ellas busca otro
// pulpejo, desplaza el reloj o estima un T90. Se aplican al sitio ya elegido.
enum LocalSupport {
  // Perfil transversal de la falange, con paso de 0,04 diámetros. Si la zona
  // que ocluye el dedo es muy clara, el umbral de la imagen entera puede quedar
  // por encima de la piel. Exigir fondo más oscuro en ambos extremos, dos
  // bordes y una única banda continua. No extrapolar un borde fuera del vídeo.
  struct Axis {
    let left, right, contrast, center: Double
    var width: Double { left+right }
    var shift: Double { (right-left)*0.5 }
  }
  static func axis(_ line: [Double]) -> Axis? {
    guard line.count == 41, line.allSatisfy(\.isFinite) else { return nil }
    let core=med(Array(line[16...24]))
    let bg=max(med(Array(line.prefix(4))),med(Array(line.suffix(4))))
    let contrast=core-bg
    guard contrast>=25 else {return nil}
    let threshold=bg+0.50*contrast
    let inside=line.indices.filter {line[$0]>=threshold}
    guard let a=inside.first,let b=inside.last,inside.count==b-a+1 else {return nil}
    let v=Axis(left:Double(20-a)*0.04,right:Double(b-20)*0.04,contrast:contrast,center:core)
    guard (0.76...1.24).contains(v.width),abs(v.shift)<=0.10 else {return nil}
    return v
  }

  static func sameAxis(_ axis:Axis,_ open:Axis) -> Bool {
    let contrast=min(axis.contrast,open.contrast)
    return abs(axis.shift-open.shift)<=0.06 && abs(axis.width-open.width)<=0.10 &&
      abs(axis.center-open.center)<=0.15*contrast &&
      abs(axis.contrast-open.contrast)<=0.20*contrast
  }

  // Comparar por cuadrante la parte inicial con dos tramos distintos.
  // Una mediana global podría compensar sectores de signo contrario.
  static func spectrum(_ zones:[[RGB]],_ t:[Double],peak:Int,end:Int,controlled:Bool=false) -> Bool {
    guard zones.count==4,t.indices.contains(peak),t.indices.contains(end),end>peak,
          t[end]-t[peak]>=0.5,t.last!-t[end]>=1,
          zones.allSatisfy({$0.count==t.count}) else {return false}
    let span=t[end]-t[peak]
    let early=(peak...end).filter{t[$0]-t[peak]<=span*0.22}
    let late=(peak...end).filter{t[$0]-t[peak]>=span*0.60}
    let tail=(end..<t.count).filter{t[$0]>=t.last!-0.76}
    guard min(early.count,late.count,tail.count)>=4 else {return false}
    for z in zones {
      func center(_ indices:[Int]) -> RGB {
        RGB(r:med(indices.map{z[$0].r}),g:med(indices.map{z[$0].g}),b:med(indices.map{z[$0].b}))
      }
      let start=center(early)
      for finish in [center(late),center(tail)] {
        let g=start.g-finish.g,r=start.r-finish.r,b=start.b-finish.b
        guard g >= (controlled ? 5 : 8),abs(r)<=0.45*g,b>0.08*g,b<0.79*g else {return false}
      }
    }
    return true
  }
}

// Contraste posterior al seguimiento. Solo puede vetar la lectura seleccionada.
// Una fuente de luz local puede cambiar la saturación con una curva suave.
// Se comparan las pendientes y el coseno de los cambios de R y B respecto de G.
enum GlareReview {
  static func votes(_ t:[Double],_ rgb:[[RGB]],crossing:Double) -> Int? {
    guard rgb.count==4,t.count>=8,t[0].isFinite,zip(t,t.dropFirst()).allSatisfy({$1.isFinite && $1>$0}),crossing.isFinite,
          let end=t.firstIndex(where:{$0>=crossing}),end>=4,
          rgb.allSatisfy({$0.count==t.count}) else {return nil}
    let windows=[T90.tailSeconds,2*T90.tailSeconds].map { span in
      t.indices.filter{ t[$0]>=t.last!-span }
    }
    guard windows.allSatisfy({$0.count>=5}) else {return nil}
    var votes=0
    for z in rgb {
      var supports=true
      for tail in windows {
        let r0=med(tail.map{z[$0].r}),g0=med(tail.map{z[$0].g}),b0=med(tail.map{z[$0].b})
        var rr=0.0,gg=0.0,bb=0.0,rg=0.0,bg=0.0
        for i in 0...end {
          let r=z[i].r-r0, g=z[i].g-g0, b=z[i].b-b0
          rr+=r*r;gg+=g*g;bb+=b*b;rg+=r*g;bg+=b*g
        }
        guard z[0].g-g0>2.5,gg>1,rr>0,bb>0,
              rg>0.15*gg,bg>0.60*gg,rg+bg>=gg,
              rg>=0.75*sqrt(rr*gg),bg>=0.90*sqrt(bb*gg) else {
          supports=false
          break
        }
      }
      if supports {votes+=1}
    }
    return votes
  }
}

struct CrossingEvidence {
  // El reloj puede seguir avanzando aunque el color permanezca congelado.
  // Exigir soporte temporal alrededor del cruce y concordancia local en 3/4 zonas.
  let zones: Int
  let changesOnBothSides: Bool
  var supported: Bool { changesOnBothSides && zones >= 3 }

  var explanation: String {
    if !changesOnBothSides {
      return "Faltan cambios de color en los 0,10 s anteriores o posteriores al cruce. Puede haber cuadros repetidos."
    }
    if zones < 3 {
      return "Solo "+String(zones)+" de 4 zonas respaldan el cruce. La recuperación no coincide en suficiente superficie."
    }
    return String(zones)+" de 4 zonas muestran cambios y cruzan el 90 % a 0,15 s o menos del cruce conjunto."
  }

  static func evaluate(_ time:[Double], _ zones:[[Double]], _ rgb:[[RGB]], at c:Double) -> Self? {
    guard c.isFinite, time.count >= 3, zones.count == 4, rgb.count == 4,
          zones.allSatisfy({ $0.count == time.count }),
          rgb.allSatisfy({ $0.count == time.count }) else { return nil }
    let window = time.indices.dropFirst().filter { abs(time[$0]-c) <= 0.35 }
    guard !window.isEmpty else { return nil }
    var before = false, after = false, votes = 0
    for (z,colors) in zip(zones,rgb) {
      var changes = 0
      for i in window {
        let a = colors[i-1], b = colors[i]
        if max(abs(a.r-b.r),abs(a.g-b.g),abs(a.b-b.b)) > 1e-5 {
          changes += 1
          if time[i] <= c && time[i] >= c-0.10 { before = true }
          if time[i] > c && time[i] <= c+0.10 { after = true }
        }
      }
      guard changes*5 >= window.count,
            let j = z.firstIndex(where: { $0 <= 0.10 }), j > 0 else { continue }
      let tc = time[j-1] + (time[j]-time[j-1])*(z[j-1]-0.10)/(z[j-1]-z[j])
      if abs(tc-c) <= 0.15 { votes += 1 }
    }
    return Self(zones:votes, changesOnBothSides:before && after)
  }

  static func evaluate(_ m:Measurement) -> Self? {
    guard let q=m.quality, let trace=m.pulp, let span=m.shot,
          span.contains(m.c.start), m.t.indices.contains(m.c.start) else { return nil }
    let start = m.c.start - span.lowerBound
    return evaluate(m.t[m.c.start...].map { $0-m.clockStart },
                    trace.quadrants.map { Array($0.dropFirst(start)) },
                    trace.sectorRGB.map { Array($0.dropFirst(start)) }, at:q.crossing.value)
  }
}

// Un intervalo de muestras con señal antes y después de la llegada en cada zona.
// Los cuadrantes pueden tener amplitudes diferentes. El reloj y el T90 son comunes.
enum LocalConsensus {
  static let explanation = "Al menos 3 de 4 zonas alcanzan el 90 % a 0,20 s o menos del cruce conjunto. En cada una hay cambios de color antes y después. La intensidad puede variar entre zonas."

  static func agrees(_ t:[Double], _ zones:[[Double]], _ rgb:[[RGB]], at c:Double) -> Bool {
    guard c.isFinite, zones.count == 4, rgb.count == 4,
          zones.allSatisfy({$0.count == t.count}), rgb.allSatisfy({$0.count == t.count}) else {return false}
    let left = t.indices.filter { t[$0] >= c-0.40 && t[$0] <= c-0.18 }
    let right = t.indices.filter { t[$0] >= c+0.18 && t[$0] <= c+0.40 }
    guard left.count >= 3, right.count >= 3, let a=left.first, let b=right.last, b>a else {return false}
    for i in (a+1)...b {
      guard t[i]>t[i-1], t[i]-t[i-1]<=0.105 else {return false}
    }
    var votes=[Double]()
    for (z,p) in zip(zones,rgb) {
      guard med(left.map{z[$0]}) >= 0.103, med(right.map{z[$0]}) <= 0.097,
            let j=z.firstIndex(where:{$0<=0.10}), j>0 else {continue}
      let tc=t[j-1]+(t[j]-t[j-1])*(z[j-1]-0.10)/(z[j-1]-z[j])
      guard abs(tc-c)<=0.20 else {continue}
      var low:Double?, high:Double?
      for i in max(1,a)...b {
        let v=p[i-1],w=p[i]
        guard max(abs(v.r-w.r),abs(v.g-w.g),abs(v.b-w.b))>1e-5 else {continue}
        if t[i]<=c {low=t[i]} else {high=t[i];break}
      }
      if let l=low, let h=high, h-l<=0.32, max(c-l,h-c)<=0.25 {votes.append(tc)}
    }
    guard votes.count>=3 else {return false}
    let center=med(votes)
    return abs(center-c)<=0.10 && med(votes.map{abs($0-center)})<=0.10
  }

  static func accepts(_ m:Measurement) -> Bool {
    guard let q=m.quality, q.state == .stable, q.identity?.reliable == true, !q.glareWarning,
          !q.rescued, m.colorEstimate?.light == false,
          q.limitations.allSatisfy({$0 == .disagreement || $0 == .repeated || $0 == .spatial}),
          let d=m.motorReview, d.follow.state == .consistent, d.followUp>=d.needed,
          let state=d.spatial?.state, state == .regular || state == .uneven,
          let x=ColorRisk.features(m), x.count==43, (0...2).contains(x[20]),
          (0...0.30).contains(x[0]), abs(x[12])<=0.06, (0...0.05).contains(x[16]) else {return false}
    let c=q.crossing.value
    guard (0.50...10).contains(c), abs(x[7])*c<=0.40,
          let s=SourceRisk.crossingModel?.score(x,at:c), s >= ((x[23]>0 || c>5) ? 0.92 : 0.87),
          let trace=m.pulp, let span=m.shot, span.contains(m.c.start),
          m.t.indices.contains(m.c.start) else {return false}
    let i=m.c.start-span.lowerBound
    return agrees(m.t[m.c.start...].map{$0-m.clockStart},
                  trace.quadrants.map{Array($0.dropFirst(i))},
                  trace.sectorRGB.map{Array($0.dropFirst(i))},at:c)
  }
}

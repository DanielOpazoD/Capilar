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

  static func evaluate(_ t:[Double],_ z:[[Double]],peak:Int,end:Int,amplitude:Double,
                       window:Double,discs:()->[[Double]]?) -> SpatialReview {
    let width=t[end]-t[peak]
    let middle=t[peak]+width/2
    var elapsed=0.0,maximum=0.0,unchanged=0.0,frames=0
    for i in (peak+1)...end where t[i]>middle {
      let dt=t[i]-max(t[i-1],middle)
      frames+=1
      if z.allSatisfy({abs($0[i]-$0[i-1])<1e-6}) {
        elapsed+=dt
        unchanged+=dt
        maximum=max(maximum,elapsed)
      } else {elapsed=0}
    }
    let fraction=min(1,2*unchanged/width)
    let sparse=maximum>max(0.20,0.08*width) || (frames>=8 && fraction>=0.50)
    func result(_ state:State)->SpatialReview {
      SpatialReview(state:state,repeated:fraction,longest:maximum,sparse:sparse)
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

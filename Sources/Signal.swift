import Foundation

// Primitivas compartidas por el motor y las pruebas de señal sin vídeo.
struct Problem: LocalizedError {
  let message: String
  let retrySignal: Bool
  enum Support { case none, geometry, spectrum, exposure }
  let support: Support
  init(_ message: String, retrySignal: Bool = false, support: Support = .none) {
    self.message = message
    self.retrySignal = retrySignal
    self.support = support
  }
  var errorDescription: String? { message }
}
struct RGB {
  var r = 0.0, g = 0.0, b = 0.0
  static func + (a: Self, b: Self) -> Self { RGB(r: a.r + b.r, g: a.g + b.g, b: a.b + b.b) }
  static func / (a: Self, k: Double) -> Self { RGB(r: a.r / k, g: a.g / k, b: a.b / k) }
  func delta(_ other: Self) -> Double { max(abs(r - other.r), abs(g - other.g), abs(b - other.b)) }
}
func med(_ v: [Double]) -> Double {
  if v.isEmpty { return 0 }
  let s = v.sorted()
  return (s[s.count / 2] + s[(s.count - 1) / 2]) * 0.5
}

// Núcleo determinista del pulpejo. Todos los tiempos son instantes reales en
// segundos. El origen y la oclusión los conserva el llamador. Ningún filtro
// añade observaciones antes del primer punto disponible.
enum T90 {
  static let tailSeconds = 0.38
  static let afterCrossing = 0.33
  static let confirmation = 0.16

  private static func validTime(_ t: [Double]) -> Bool {
    guard let first = t.first, first.isFinite else { return false }
    for i in 1..<t.count where !t[i].isFinite || t[i] <= t[i - 1] { return false }
    return true
  }

  // En un salto sin cruce interpolable se conserva el instante de confirmación.
  static func interpolate(_ t0: Double, _ t1: Double, left: Double, right: Double) -> Double {
    guard left < 90, right >= 90, right > left else { return t1 }
    return t0 + (t1 - t0) * (90 - left) / (right - left)
  }

  struct Curve {
    let peak,end:Int
    let baseline,amp:Double
    let values:[Double]
  }
  // Mediana temporal de tres muestras. Se usa antes de comprobar concordancia.
  static func filter3(_ v:[Double]) -> [Double] {
    v.indices.map { i in med([v[max(0,i-1)],v[i],v[min(i+1,v.count-1)]]) }
  }
  // Ajuste isotónico decreciente (PAVA). Solo ordena la curva tras el pico,
  // después de verificar las señales observadas. No reconstruye la oclusión.
  static func decreasing(_ v:[Double],from peak:Int) -> [Double] {
    var out=v,block=[(avg:Double,count:Int)]()
    for j in (peak+1)..<v.count {
      var a=v[j],n=1
      while let last=block.last,last.avg<a {
        block.removeLast()
        a=(a*Double(n)+last.avg*Double(last.count))/Double(n+last.count)
        n+=last.count
      }
      block.append((a,n))
    }
    var k=peak+1
    out[peak]=1
    for b in block {
      for _ in 0..<b.count {out[k]=min(1,b.avg);k+=1}
    }
    return out
  }
  // Media local de duración fija tras la mediana. No toma muestras
  // anteriores al pico ni mezcla píxeles de cuadrantes distintos.
  static func temporal(_ x:[Double],_ t:[Double],_ p:Int) -> [Double] {
    var a=filter3(x)
    let source=a
    a[p]=1
    for j in p+1..<x.count {
      let width=min(0.10,0.90*(t[j]-t[p]))
      var total=0.0,w=0.0
      var left=j
      while left>p && t[j]-t[left-1]<width {left-=1}
      var k=left
      while k<x.count && t[k]-t[j]<width {
        let factor=1-abs(t[k]-t[j])/width
        total+=source[k]*factor;w+=factor;k+=1
      }
      a[j]=total/max(1,w)
    }
    return a
  }
  struct Agreement {
    let signal:[Double],regions:[[Double]],end:Int,gap:Double,worst:Double
  }
  static func joint(_ traces:[[RGB]],_ t:[Double],_ main:Curve,chromatic:Bool=false, window:Double=tailSeconds) throws -> Agreement {
    guard window.isFinite, window>0, traces.count == 4, validTime(t), t.indices.contains(main.peak),
          t.indices.contains(main.end), main.end > main.peak else {
      throw Problem("Series de tiempo incompatibles.")
    }
    let p=main.peak,n=t.count
    let tail=t.indices.filter{t[$0]>=t.last!-window}
    let fail=Problem("Los cuadrantes del pulpejo no muestran una recuperación concordante.", retrySignal:true)
    var zones=[[Double]](),ends=[Int]()
    // Proyectar el cambio de cada cuadrante sobre su propio vector RGB.
    // El origen es la mediana final. La escala local evita dar más peso
    // al sector más brillante. El instante del pico sigue siendo común.
    for z in traces {
      guard z.count==n, z.allSatisfy({ $0.r.isFinite && $0.g.isFinite && $0.b.isFinite }) else {throw fail}
      let r=filter3(z.map{$0.r}),g=filter3(z.map{$0.g}),b=filter3(z.map{$0.b})
      let r0=med(tail.map{r[$0]}),g0=med(tail.map{g[$0]}),b0=med(tail.map{b[$0]})
      let dr=r[p]-r0,dg=g[p]-g0,db=b[p]-b0
      let norm=dr*dr+dg*dg+db*db
      let amplitude=100*(log(max(1,g[p])/max(1,r[p]))-log(max(1,g0)/max(1,r0)))
      guard dg>2.5,amplitude>max(2.0,main.amp*0.46),amplitude<1.65*main.amp,norm>16 else {throw fail}
      var raw=[Double]()
      for j in 0..<n {
        let projected=(r[j]-r0)*dr+(g[j]-g0)*dg+(b[j]-b0)*db
        if chromatic {
          let delta=100*(log(max(1,g[j])/max(1,r[j]))-log(max(1,g0)/max(1,r0)))
          raw.append(0.65*delta/amplitude+0.35*(g[j]-g0)/dg)
        } else {raw.append(projected/norm)}
      }
      let y=temporal(raw,t,p)
      guard med(tail.map{abs(y[$0])})<0.105,y[p...].max()!<1.24 else {throw fail}
      zones.append(y)
      let fit=decreasing(y,from:p)
      guard let e=(p+1..<n).first(where:{fit[$0]<=0.1}) else {throw fail}
      ends.append(e)
    }
    // Cada zona se contrasta con la mediana de las otras tres. Comprobar la
    // evolución completa evita que dos cruces aislados decidan el resultado.
    var worst=0.0
    let last=min(n-1,main.end+2)
    for k in 0..<4 {
      let other=(0..<4).filter{$0 != k}
      var ss=0.0,weight=0.0,maximum=0.0
      for j in p...last {
        let reference=med(other.map{zones[$0][j]})
        let difference=abs(zones[k][j]-reference)
        let dt=t[j]-t[max(0,j-1)]
        ss+=difference*difference*dt;weight+=dt;maximum=max(maximum,difference)
      }
      let error=sqrt(ss/max(0.001,weight))
      guard error<0.14,maximum<0.40 else {throw fail}
      worst=max(worst,error)
    }
    let median=t.indices.map{j in med(zones.map{$0[j]})}
    let signal=decreasing(median,from:p)
    guard let end=(p+1..<n).first(where:{signal[$0]<=0.10}),
      t[end]-t[p]>=0.22,t[n-1]-t[end]>=afterCrossing,
      (end..<n).prefix(while:{t[$0]-t[end]<confirmation}).allSatisfy({median[$0]<=0.17}),
      median[end...].allSatisfy({abs($0)<0.22}) else {throw Problem("La recuperación conjunta no se mantiene estable.", retrySignal:true)}
    let gap=med(ends.map{abs(t[$0]-t[end])})
    guard gap<max(0.17,0.20*(t[end]-t[p])) else {throw fail}
    return Agreement(signal:signal,regions:zones,end:end,gap:gap,worst:worst)
  }
  static func curve(_ x:[Double],_ t:[Double],sub:Bool=false, window:Double=tailSeconds) -> Curve? {
    let n=x.count
    guard window.isFinite, window>0, n>=13, t.count == n, validTime(t), x.allSatisfy({ $0.isFinite }), t[n-1]-t[0]>0.90 else {return nil}
    let y=x.indices.map{i -> Double in
      if sub && i>=2 && i<n-2 {
        let v=Array(x[i-2...i+2]).sorted()
        return (v[1]+2*v[2]+v[3])/4
      }
      return med(Array(x[max(0,i-1)...min(n-1,i+1)]))
    }
    let tail=y.indices.filter{t[$0]>=t[n-1]-window}
    let base=med(tail.map{y[$0]})
    let early=y.indices.filter{t[$0]-t[0]<=0.165}
    let p=early.max{y[$0]<y[$1]}!
    let a=y[p]-base
    let noise=med(tail.map{abs(y[$0]-base)})
    guard a>max(sub ? 3.2:4.2,noise*(sub ? 5:7)), a<37, abs(y[tail[0]]-y[n-1])<max(1.35,0.12*a),
      y[p...].max()!<=y[p]+0.10*a else {return nil}
    let limit=base+0.1*a
    guard let end=(p+1..<n).first(where:{j in
      if y[j]>limit {return false}
      let span=(j..<n).prefix{t[$0]-t[j]<confirmation}
      return span.allSatisfy{y[$0]<=limit+max(0.04*a,noise)}
    }), t[end]-t[p]>=0.22, t[n-1]-t[end]>=afterCrossing else {return nil}
    var lowest=y[p], rebound=0.0
    for j in p..<n {
      lowest=min(lowest,y[j]);rebound=max(rebound,y[j]-lowest)
    }
    guard rebound<max(sub ? 2.4:1.8,0.20*a),y[end...].allSatisfy({abs($0-base)<max(1.9,0.21*a)}) else{return nil}
    return Curve(peak:p,end:end,baseline:base,amp:a,values:y)
  }
}

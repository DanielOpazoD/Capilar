import Foundation

// El tiempo cero sigue siendo el primer cuadro de retirada. El ajuste es
// secundario. No modifica la señal, el inicio ni los cruces observados.
struct TimeBand {
  let value, rawLower, rawUpper: Double
  let scale: Double
  var lower: Double { max(0,value-scale*(value-rawLower)) }
  var upper: Double { value+scale*(rawUpper-value) }
}

// Los límites se acumulan aunque otro control ya haya impedido mostrar
// una cifra. Los identificadores son estables para la exportación.
enum PointLimit: String {
  case duration = "seguimiento_breve"
  case plateau = "meseta_sin_confirmar"
  case rest = "reposo_discordante"
  case fit = "ajuste_incierto"
  case disagreement = "cruce_y_ajuste"
  case variability = "cruce_variable"
  case alternative = "segunda_referencia"
  case repeated = "color_repetido"
  case spatial = "contraste_desigual"
  case growing = "ajuste_creciente"
  case optical = "control_variable"
  case possibleGlare = "posible_reflejo_rgb"
  case missingReview = "revision_incompleta"
  case axis = "eje_local"
  case spectrum = "espectro_local"
  case exposureSupport = "luz_verificada"
  case gradual = "retirada_gradual"
}

struct FingerReview {
  enum Conflict: String {
    case track = "Se perdió la continuidad entre los dedos. Mantén separadas y visibles las falanges."
    case sweep = "El operador pasó sobre un dedo que seguía visible. No se confirmó dónde aplicó presión."
    case doubleContact = "Hay retiradas en ambos lados de dos pulpejos. Graba una sola compresión."
    case active = "También cambió el color de un dedo vecino. No se puede aislar el pulpejo presionado."
  }
  let neighbors: Int
  var conflict: Conflict?
  var linked=false, covered=false, allChecked=true
  var displacement: Double?
  var neighborChange: Double?
  var reliable: Bool {
    conflict == nil && linked && covered && allChecked &&
      (displacement ?? .infinity)<0.25 && abs(neighborChange ?? 0)<2
  }
}

struct RecoveryQuality {
  enum State: String {
    case stable = "estable"
    case changing = "no_alcanzada"
    case uncertain = "sin_confirmar"
  }
  let state: State
  let stableFrom: Double?
  var reportPoint: Bool
  let observed: [TimeBand]   // T50, T63, T80, T90
  let fitted: TimeBand?
  let slope, offset, power, error: Double?
  let frame, sensitivity: Double
  let restDifference: Double?
  let cuts, replicates, fitReplicates: Int
  let rescued: Bool
  var identity: FingerReview?
  var glareVotes: Int?
  var glareWarning: Bool { (glareVotes ?? 0)>=3 }
  var limitations = [PointLimit]()
  var crossing: TimeBand { observed[3] }
}

enum Stability {
  static let levels = [0.50,0.63,0.80,0.90]
  static let longWindow = 0.76
  // Escalas del conjunto de calibración. Nunca se estiman con el vídeo de entrada.
  static let crossingScale = [2.99,3.39,2.86,2.48]
  static let fitScale = 2.97

  static func crossing(_ y: [Double], _ t: [Double], level: Double = 0.90) -> Double? {
    let limit = level == 0.90 ? 0.10 : 1-level
    guard let j=y.firstIndex(where:{$0<=limit}),j>0,j<t.count else {return nil}
    let a=y[j-1], b=y[j]
    if level == 0.90 {
      return T90.interpolate(t[j-1],t[j],left:(1-a)*100,right:(1-b)*100)
    }
    return t[j-1]+(t[j]-t[j-1])*(a-limit)/(a-b)
  }

  // y(t) = B + A exp(-ln(10) (t/T)^p). A y B son libres. T es el
  // T90 desde la retirada del modelo, aun si el pico visible es tardío.
  struct Model {
    let time, shape, base, amplitude, rms, conditioning: Double
    func prediction(_ t: Double) -> Double {
      base + amplitude * exp(-log(10.0)*pow(t/time,shape))
    }
  }

  // Proyección variable. Resolver A y B en cada iteración, ortogonalizar
  // las derivadas de log(T) y p respecto de 1 y exp(-z) antes de actualizar.
  // Se limita la influencia de muestras aisladas mediante pesos robustos.
  static func fit(_ x: [Double], _ y: [Double], initial: Double,
                          shape: Double, iterations: Int = 18, fixedZero: Bool = false) -> Model? {
    let n=x.count
    var duration=initial, p=shape, weights=Array(repeating:1.0,count:n)
    let logs=x.map { log(max(1e-10,$0)) }
    var e=weights, dx=weights, dp=weights
    for iteration in 0..<iterations {
      let logT=log(duration)
      var w=0.0, u=0.0, v=0.0, f=0.0, g=0.0
      var sx=0.0, sp=0.0, ex=0.0, ep=0.0
      for i in x.indices {
        let l=logs[i]-logT
        let z=log(10.0)*exp(p*l), a=exp(-z), b=weights[i]
        e[i]=a; dx[i]=z*a*p; dp[i] = -z*a*l
        w+=b; u+=b*a; v+=b*a*a; f+=b*y[i]; g+=b*y[i]*a
        sx+=b*dx[i]; sp+=b*dp[i]; ex+=b*a*dx[i]; ep+=b*a*dp[i]
      }
      let den=w*v-u*u
      guard den>1e-8 else {return nil}
      // Con señal centrada en una meseta medida, el término constante
      // desaparece. Proyectar también los gradientes sobre la base reducida.
      guard v>1e-10 else {return nil}
      let a = fixedZero ? g/v : (g*w-f*u)/den
      let b = fixedZero ? 0 : (f-a*u)/w
      guard a>0.20, a<10 else {return nil}
      let ax = fixedZero ? ex/v : (ex*w-sx*u)/den, bx = fixedZero ? 0 : (sx-ax*u)/w
      let ap = fixedZero ? ep/v : (ep*w-sp*u)/den, bp = fixedZero ? 0 : (sp-ap*u)/w
      var xx=0.0, pp=0.0, xp=0.0, rx=0.0, rp=0.0, ss=0.0
      for i in x.indices {
        let r=y[i]-b-a*e[i], weight=weights[i]
        let h=a*(dx[i]-bx-ax*e[i]), k=a*(dp[i]-bp-ap*e[i])
        xx+=weight*h*h; pp+=weight*k*k; xp+=weight*h*k
        rx+=weight*h*r; rp+=weight*k*r; ss+=r*r
        weights[i]=1/sqrt(1+(r/0.045)*(r/0.045))
      }
      let det=xx*pp-xp*xp
      guard det>1e-12 else {return nil}
      let change=(rx*pp-rp*xp)/det, delta=(rp*xx-rx*xp)/det
      if iteration>=2 && max(abs(change),abs(delta))<0.0005 {
        let condition=(xx+pp)*(xx+pp)/det
        guard (0.51...2.79).contains(p),duration>x[0], duration<1.8*x.last!,
              abs(b)<0.65, a<3.5, condition<800, det/pp>0.0002*w else {return nil}
        return Model(time:duration,shape:p,base:b,amplitude:a,
                     rms:sqrt(ss/Double(n)),conditioning:condition)
      }
      duration *= exp(min(0.30,max(-0.30,change)))
      p=min(2.8,max(0.5,p+min(0.38,max(-0.38,delta))))
      if duration<0.05 || duration>4*x.last! {return nil}
    }
    return nil
  }

  private static func matchedFit(_ t:[Double],_ y:[Double],_ observed:Double) -> Model? {
    guard let a=fit(t,y,initial:observed,shape:1),
          let b=fit(t,y,initial:observed*1.25,shape:1.7),
          abs(a.time-b.time)<max(0.01,0.015*a.time),
          a.rms<0.065, a.amplitude>0.55, t.last! >= 0.75*a.time,
          a.prediction(t[0])-a.prediction(t.last!) > 0.30*a.amplitude else {return nil}
    return a
  }

  private struct Tail {
    let start, slope, offset: Double?
    let changing: Bool
    let cuts: [Double]
  }

  private static func tail(_ t:[Double], _ zones:[[Double]], _ y:[Double],
                           _ end: Double, _ model: Model?, _ window: Double) -> Tail {
    let last=t.last!, width=max(1,0.5*end)
    let final=t.indices.filter {t[$0]>=last-window}
    let base=med(final.map {y[$0]})
    let noise=max(0.005,1.4826*med(final.map{abs(y[$0]-base)}))
    let offset=model.map { ($0.base-base)/$0.amplitude }
    let span=t.indices.filter { t[$0]>=last-width }
    var slope: Double?
    if span.count>=6, last-t[0]>=width-1e-8 {
      let middle=span.reduce(0.0) { $0+t[$1] }/Double(span.count)
      var xx=0.0, xy=0.0
      for j in span {
        let dt=t[j]-middle
        xx+=dt*dt; xy+=dt*y[j]
      }
      slope=xy/xx
    }
    // Acortar la señal ya proyectada y recalcular la referencia sin
    // cambiar el dedo, el inicio ni la posición de las cuatro zonas.
    var cuts=[Double]()
    for delta in [0.18,0.36,0.54] {
      let n=t.prefix(while:{$0<=last-delta}).count
      guard n>6,t[n-1]>=end+0.10 else {continue}
      let indices=(0..<n).filter {t[$0]>=t[n-1]-window}
      let bias=zones.map { z in med(indices.map {z[$0]}) }
      guard bias.allSatisfy({abs($0)<0.25}) else {continue}
      let z=(0..<n).map { i in
        med((0..<4).map { j in (zones[j][i]-bias[j])/(1-bias[j]) })
      }
      if let e=crossing(T90.decreasing(z,from:0),t),t[n-1]-e>=T90.afterCrossing {
        cuts.append(e)
      }
    }
    let changing=abs(slope ?? 0)>0.025 || abs(offset ?? 0)>0.03
    let margin=max(0.09,min(0.20,(end-t[0])*0.085))
    let sensitive=cuts.prefix(2).map {abs(end-$0)}.max() ?? .infinity
    // Primera muestra del tramo terminal continuo y próximo a la mediana.
    // La marca es retrospectiva. No se sustituye con ella el cruce al 90 %.
    let bound=min(0.065,max(0.036,3*noise))
    let first=(y.indices.last{abs(y[$0]-base)>bound} ?? 0)+1
    let supported = !changing && slope != nil && offset != nil && noise<0.026 &&
      cuts.count>=2 && sensitive<=margin && last>=1.75*end && first<t.count &&
      t[first]>=end && last-t[first]>=0.36
    return Tail(start:supported ? t[first] : nil,slope:slope,offset:offset,
                changing:changing,cuts:cuts)
  }

  struct RandomStream {
    private var state: UInt64 = 0x2C0F7631CC93A571
    mutating func index(_ n: Int) -> Int {
      state = state &* 6364136223846793005 &+ 1442695040888963407
      return Int((state >> 32) % UInt64(n))
    }
  }

  // Los mismos bloques de residuos en las cuatro zonas conservan
  // fluctuaciones comunes. Para el ajuste se remuestrean los residuos
  // del modelo. El inicio se mueve dentro del intervalo de muestreo.
  private static func bootstrap(_ t:[Double],_ zones:[[Double]],_ y:[Double],
                                _ model:Model?,_ step:Double,_ frame:Double,
                                _ window:Double) -> ([[Double]],[Double]) {
    let n=t.count
    let block=min(n,max(2,Int((0.16/step).rounded())))
    let radius=max(2,Int((0.14/step).rounded()))
    let terminal=t.indices.filter { t[$0]>=t.last!-window }
    let low=zones.map { z in
      z.indices.map { j -> Double in
        let r=min(radius,j,n-1-j)
        let v=z[(j-r)...(j+r)]
        return v.reduce(0,+)/Double(v.count)
      }
    }
    let residual=(0..<4).map { k in zip(zones[k],low[k]).map(-) }
    let predicted=model.map { m in t.map {m.prediction($0)} } ?? []
    let errors=zip(y,predicted).map(-)
    var rng=RandomStream(), samples=Array(repeating:[Double](),count:4), fits=[Double]()
    for _ in 0..<64 {
      var draw=low, synthetic=predicted
      for j in stride(from:0,to:n,by:block) {
        let src=rng.index(n-block+1)
        for i in 0..<min(n-j,block) {
          if j+i>0 {
            for k in 0..<4 { draw[k][j+i]+=residual[k][src+i] }
          }
          if model != nil { synthetic[j+i]+=errors[src+i] }
        }
      }
      let extra=frame*Double(rng.index(10000))/10000
      if let m=model,
         let f=fit(t.map{$0+extra},synthetic,initial:m.time,shape:m.shape,iterations:12) {
        fits.append(f.time)
      }
      let b=draw.map { z in med(terminal.map {z[$0]}) }
      guard b.allSatisfy({abs($0)<0.5}) else {continue}
      let z=(0..<n).map { j in med((0..<4).map { k in (draw[k][j]-b[k])/(1-b[k]) }) }
      let signal=T90.decreasing(z,from:0)
      for (i,level) in levels.enumerated() {
        if let e=crossing(signal,t,level:level) { samples[i].append(e+extra) }
      }
    }
    return (samples,fits)
  }

  static func evaluate(_ t:[Double],_ zones:[[Double]],startFrame:Double,
                       restDifference:Double?=nil,rescued:Bool=false) -> RecoveryQuality? {
    guard t.count>=8,t[0]>=0,t[0].isFinite,startFrame.isFinite,startFrame>0,
          zip(t,t.dropFirst()).allSatisfy({$1.isFinite && $1>$0}),
          zones.count==4,zones.allSatisfy({$0.count==t.count && $0.allSatisfy(\.isFinite)})
          else {return nil}
    let step=med(zip(t.dropFirst(),t).map(-))
    guard step>=0.001 else {return nil}
    let y=t.indices.map { i in med(zones.map{$0[i]}) }
    guard abs(y[0]-1)<1e-6,abs(y.last!)<0.22 else {return nil}
    let signal=T90.decreasing(y,from:0)
    let times=levels.compactMap {crossing(signal,t,level:$0)}
    guard times.count==4 else {return nil}
    let end=times[3], window=rescued ? longWindow : T90.tailSeconds
    let model=matchedFit(t,y,end)
    let tail=tail(t,zones,y,end,model,window)
    let (samples,fits)=bootstrap(t,zones,y,model,step,startFrame,window)
    let loss=max(0,end-(tail.cuts.min() ?? end))
    func band(_ value:Double,_ draws:[Double],_ others:[Double],
              _ left:Double,_ right:Double,_ scale:Double) -> TimeBand {
      var bounds=others+[value]
      let sorted=draws.sorted()
      if sorted.count>=48 {
        bounds += [sorted[sorted.count/20], sorted[sorted.count-1-sorted.count/20]]
      }
      let floor=max(step,value*min(0.15,max(0.045,value*0.025)))
      let minus=max(floor,value-bounds.min()!,left)
      let plus=max(floor+startFrame,bounds.max()!-value,right)
      return TimeBand(value:value,rawLower:max(0,value-minus),rawUpper:value+plus,scale:scale)
    }
    var fitted:TimeBand?
    if let m=model, fits.count>=48 {
      let interval=band(m.time,fits,[],t[0]*0.35,0,fitScale)
      if interval.rawUpper-interval.rawLower<m.time {
        fitted=interval
      }
    }
    var leaveOut=Array(repeating:[Double](),count:4)
    for exclude in 0..<4 {
      let keep=(0..<4).filter {$0 != exclude}
      let z=t.indices.map { i in med(keep.map {zones[$0][i]}) }
      let s=T90.decreasing(z,from:0)
      for (i,level) in levels.enumerated() {
        if let e=crossing(s,t,level:level) {leaveOut[i].append(e)}
      }
    }
    var observed=[TimeBand]()
    let missing=max(0,1.75*end-t.last!)
    for i in levels.indices {
      let extra=i==3 ? max(loss,0.65*missing) : 0
      if i==3, let fit=fitted { leaveOut[i].append(fit.value) }
      observed.append(band(times[i],samples[i],leaveOut[i],t[0],extra,crossingScale[i]))
    }
    // Una meseta ópticamente estable no garantiza precisión temporal.
    // Reservar la mitad del margen para el desacuerdo de los dos métodos.
    let tolerance=max(0.15,0.05*end)
    let agrees=fitted.map { abs($0.value-end)<=0.5*tolerance } ?? false
    let deviations=samples[3].map {abs($0-end)}.sorted()
    let repeatable=deviations.count>=48 && deviations[9*deviations.count/10]<=tolerance
    // Una cola lenta puede engañar simultáneamente al cruce y al ajuste.
    // El parecido con el reposo no permite acortar el seguimiento.
    // La guía se considera cumplida con 10 s (15 si a los 5 s aún
    // no hay un retorno del 90 %). La señal de reposo nunca fija el cero.
    let reference=max(end,fitted?.value ?? end)
    let guide=reference>=5 ? 15.0 : 10.0
    let enough=t.last!+step>=min(3*reference,guide)
    let ready=enough && tail.start != nil && fitted != nil && samples[3].count>=48 &&
               abs(restDifference ?? 0)<=0.15
    let state:RecoveryQuality.State = tail.changing ? .changing : (ready ? .stable : .uncertain)
    var limits=[PointLimit]()
    if !enough {limits.append(.duration)}
    if tail.start == nil {limits.append(.plateau)}
    if abs(restDifference ?? 0)>0.15 {limits.append(.rest)}
    if fitted == nil {limits.append(.fit)}
    else if !agrees {limits.append(.disagreement)}
    if !repeatable {limits.append(.variability)}
    if rescued {limits.append(.alternative)}
    return RecoveryQuality(state:state,stableFrom:ready ? tail.start : nil,
      reportPoint:ready && agrees && repeatable && !rescued,
      observed:observed,fitted:fitted,slope:tail.slope,offset:tail.offset,
      power:model?.shape,error:model?.rms,frame:startFrame,sensitivity:loss,
      restDifference:restDifference,cuts:tail.cuts.count,replicates:samples[3].count,
      fitReplicates:fits.count,rescued:rescued,limitations:limits)
  }
}

extension RecoveryQuality {
  static let csvNames = [
    "meseta_estado","meseta_desde_video_s","meseta_desde_retirada_s","t90_presentacion",
    "t90_min_s","t90_max_s","t90_ajuste_s","ajuste_min_s","ajuste_max_s",
    "ajuste_menos_cruce_s","ajuste_forma","ajuste_rms","pendiente_fraccion_s",
    "asintota_menos_final_fraccion","reposo_menos_final_fraccion","incertidumbre_inicio_s",
    "recortes","sensibilidad_recorte_s","remuestreos_cruce","remuestreos_ajuste",
    "ventana_final_s","segunda_referencia",
    "t50_s","t50_min_s","t50_max_s","t63_s","t63_min_s","t63_max_s",
    "t80_s","t80_min_s","t80_max_s"
  ]

  static func fields(_ quality:RecoveryQuality?,clock:Double) -> [String] {
    guard let q=quality else {return Array(repeating:"",count:csvNames.count)}
    func f(_ value:Double?) -> String {
      value.map{String(format:"%.6f",$0)} ?? ""
    }
    let fit=q.fitted
    var row=[q.state.rawValue,f(q.stableFrom.map{clock+$0}),f(q.stableFrom),
             q.reportPoint ? "puntual_e_intervalo" : "solo_intervalo",
             f(q.crossing.lower),f(q.crossing.upper),f(fit?.value),f(fit?.lower),f(fit?.upper),
             f(fit.map{$0.value-q.crossing.value}),f(q.power),f(q.error),f(q.slope),
             f(q.offset),f(q.restDifference),f(q.frame),String(q.cuts),f(q.sensitivity),
             String(q.replicates),String(q.fitReplicates),
             f(q.rescued ? Stability.longWindow : T90.tailSeconds),q.rescued ? "1":"0"]
    for band in q.observed.prefix(3) {
      row += [f(band.value),f(band.lower),f(band.upper)]
    }
    return row
  }
}

// Límite de presentación, en segundos desde el primer movimiento de retirada.
// No modifica el T90 técnico ni convierte una abstención en tiempo prolongado.
enum PulpWindow: Equatable {
  case ordinary, lowerBound(Int), unresolved(Int), unusable

  static func classify(elapsed: Double, band: TimeBand, fit: TimeBand?,
                       point: Bool, reliable: Bool) -> Self {
    guard elapsed.isFinite, elapsed >= 0, band.value.isFinite, band.lower.isFinite,
          band.upper.isFinite, band.lower <= band.value, band.value <= band.upper,
          band.value >= 0, band.value <= elapsed + 1e-6 else { return .unusable }
    guard elapsed >= 8 else { return .ordinary }
    let limit = elapsed >= 10 ? 10 : 8
    let time = Double(limit)
    guard band.value >= time || (!point && band.upper >= time) else { return .ordinary }
    guard reliable else { return .unusable }
    guard point, band.lower >= time, let fit, fit.lower.isFinite, fit.value.isFinite,
          fit.lower <= fit.value, fit.lower >= time else { return .unresolved(limit) }
    return .lowerBound(limit)
  }

  var title: String? {
    switch self {
    case .ordinary: return nil
    case .lowerBound(let limit): return "≥\(limit) s"
    case .unresolved(let limit): return "Sin confirmar a los \(limit) s"
    case .unusable: return "No evaluable"
    }
  }

  var note: String? {
    switch self {
    case .ordinary: return nil
    case .lowerBound: return "Relleno prolongado según el modelo. Límite de presentación."
    case .unresolved: return "No se pudo precisar si el color alcanzó el 90 % dentro del plazo."
    case .unusable: return "No se puede establecer la duración con esta señal."
    }
  }
}

extension RecoveryQuality {
  func window(elapsed: Double, conflict: Bool) -> PulpWindow {
    guard observed.count == 4 else { return .unusable }
    let clean = !conflict && !glareWarning && identity?.conflict == nil
    return PulpWindow.classify(elapsed: elapsed, band: crossing, fit: fitted,
                               point: reportPoint && state == .stable, reliable: clean)
  }
}

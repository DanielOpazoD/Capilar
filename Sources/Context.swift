import Foundation

// Solo se evalúa tras aceptar el mismo pulpejo y pasar todos los vetos.
// El motor de contraste no sustituye el tiempo principal ni su intervalo.
struct MotorReview {
  enum Engine: String {
    case crossing = "cruce"
    case free = "asintota_libre"
    case anchored = "meseta_fija"
    case none = "sin_seleccion"
    var title: String {
      switch self {
      case .crossing: return "Cruce observado"
      case .free: return "Asíntota libre"
      case .anchored: return "Meseta fija"
      case .none: return "Sin motor de contraste"
      }
    }
  }
  enum Context: String {
    case limited = "color_repetido"
    case uneven = "contraste_desigual"
    case growing = "ajuste_creciente"
    case sectorAgreement = "ritmo_concordante"
    case blockAgreement = "bloques_concordantes"
    case endpointAgreement = "cruce_local_concordante"
    case timing = "resolucion_temporal"
    case confirmed = "cruce_confirmado"
    case level = "final_estable"
    case changing = "nivel_final_variable"
    case alternative = "segunda_referencia"
    case short = "seguimiento_breve"
    case exposure = "control_variable"
    case spatial = "discordancia_espacial"
    case rest = "reposo_discordante"
    case divergence = "modelos_discordantes"
    case unsupported = "ajuste_incierto"
    var message: String {
      switch self {
      case .limited: return "El color se repite entre cuadros cerca del cruce. Usa el original con mayor calidad de grabación."
      case .uneven: return "El contraste cambia de forma desigual entre zonas. Revisa la posición y la luz sobre el pulpejo."
      case .growing: return "El ajuste aumenta con la duración observada. Prolonga la toma y revisa el color al final."
      case .sectorAgreement: return "Las zonas difieren en contraste, pero conservan el ritmo al cambiar la ventana y alternar los cuadros."
      case .blockAgreement: return "El cruce se conserva al quitar cuadros repetidos y al comprobar las zonas en bloques de tiempo alternos."
      case .endpointAgreement: return "El verde, la luminosidad y el tramo inicial respaldan el cruce en la zona medida."
      case .timing: return "La duración de los cuadros repetidos, el muestreo y la diferencia entre cálculos dejan demasiada incertidumbre para una cifra."
      case .confirmed: return "La meseta y la repetibilidad respaldan el cruce visible."
      case .level: return "El tramo final permite fijar el color de referencia y comprobar el ajuste."
      case .changing: return "El ajuste libre permite comprobar la curva sin fijar el nivel final."
      case .alternative: return "Hizo falta otra ventana de referencia. Revisa la retirada y la iluminación."
      case .short: return "Falta seguimiento para elegir entre modelos. Graba 10–15 s tras soltar."
      case .exposure: return "Cambia el color de la piel vecina. Evita sombras y fija la exposición y el balance de blancos."
      case .spatial: return "Los sectores discrepan. Revisa el sitio, los dedos vecinos y los reflejos."
      case .rest: return "El final difiere del reposo. Revisa el movimiento de la cámara y la luz."
      case .divergence: return "Los ajustes difieren demasiado. Comprueba si el final quedó cortado."
      case .unsupported: return "La curva no permite un ajuste reproducible. Revisa la grabación."
      }
    }
  }

  struct Anchor {
    let value, lower, upper, shape, rms, duration: Double
    let samples: Int
  }
  let follow:FollowUp
  let spatial:SpatialReview?
  var pointLimits:[PointLimit] {
    var limits=[PointLimit]()
    if spatial?.sparse == true && context != .endpointAgreement {limits.append(.repeated)}
    if spatial?.state == .uneven && context != .sectorAgreement && context != .blockAgreement && context != .endpointAgreement {limits.append(.spatial)}
    if follow.state == .unstable {limits.append(.growing)}
    if follow.opticalRange>0.15 {limits.append(.optical)}
    return limits
  }
  var limitsPoint:Bool { !pointLimits.isEmpty }
  let engine: Engine
  let context: Context
  let value: Double?
  let anchor: Anchor?
  let controlRange: Double
  let followUp: Double
  let needed: Double
  let disagreement: Double?
  // Se registra solo para propuestas que superan las demás comprobaciones.
  var hiddenFraction: Double?
  var temporal:TemporalReview?
  var endpoint:EndpointReview?
  var refresh:RefreshReview?
  var curve:CurveEvidence?
  // Dos contrastes concordantes frente al mismo cruce durante un cambio
  // óptico. Son datos de la misma grabación y pueden compartir sesgo.
  var lightConflict:Bool {
    guard let e=endpoint,follow.opticalRange>0.015 else {return false}
    let m=max(0.15,0.05*e.observed)
    return e.observed-e.green>0.5*m && (e.observed-e.luma>m || e.observed-e.early>m)
  }
  enum LocalStatus:String {
    case conflict = "discrepancia_extrema"
    case limited = "apoyo_limitado"
    case consistent = "concordancia_local"
  }
  var localStatus:LocalStatus? {
    guard let endpoint else {return nil}
    if endpoint.conflict && (spatial?.repeated ?? 0)>0 {return .conflict}
    return endpoint.supported ? .consistent : .limited
  }

  // El control vecino solo detecta variaciones. Restarlo al pulpejo
  // también puede borrar cambios de color reales compartidos.
  static func variation(_ control:[Double], amplitude:Double) -> Double? {
    guard control.count>=8, amplitude.isFinite, amplitude>0,
          control.allSatisfy(\.isFinite) else {return nil}
    let x=T90.filter3(control).sorted()
    let trim=x.count/10
    return (x[x.count-1-trim]-x[trim])/amplitude
  }

  // La meseta se observa en el último cuarto visible, hasta dos segundos.
  // Después de centrar, solo se estiman amplitud, T90 y forma. El inicio
  // se mantiene en la retirada, aunque las primeras muestras estén ocultas.
  private static func anchored(_ t:[Double],_ z:[[Double]], _ q:RecoveryQuality,
                               step:Double) -> Anchor? {
    let last=t.last!, span=last-t[0], width=min(2,0.25*span)
    let cutoff=last-width
    let indices=t.indices.filter{t[$0]>=cutoff}
    guard width>=0.36,indices.count>=6,cutoff>q.crossing.value,
          let slope=q.slope,abs(slope)<=0.025 else {return nil}
    let y=t.indices.map {i in med(z.map{$0[i]})}
    let base=med(indices.map{y[$0]})
    let noise=med(indices.map{abs(y[$0]-base)})
    let center=indices.reduce(0.0){$0+t[$1]}/Double(indices.count)
    var xy=0.0,xx=0.0
    for i in indices {
      let dt=t[i]-center
      xy+=dt*y[i];xx+=dt*dt
    }
    guard abs(base)<=0.03,noise<0.03,xx>0,abs(xy/xx)<=0.025 else {return nil}

    func solve(_ times:[Double],_ trace:[Double],_ tail:[Int],
               _ initial:Double,_ shape:Double) -> Stability.Model? {
      let b=med(tail.map{trace[$0]}), amplitude=trace[0]-b
      guard amplitude>0.5 else {return nil}
      let centered=trace.map {($0-b)/amplitude}
      guard let m=Stability.fit(times,centered,initial:initial,shape:shape,fixedZero:true),
            m.time<times[tail[0]],m.rms<0.065,m.amplitude>0.55 else {return nil}
      return m
    }
    let observed=q.crossing.value
    guard let m=solve(t,y,indices,observed,1),
          let second=solve(t,y,indices,observed*1.25,1.7),
          abs(m.time-second.time)<max(0.01,0.015*m.time) else {return nil}

    // La incertidumbre de la referencia forma parte del remuestreo. Se
    // estima nuevamente la meseta en cada réplica de la señal conjunta.
    let prediction=t.map{base+(y[0]-base)*m.prediction($0)}
    let residual=zip(y,prediction).map(-)
    let block=min(t.count,max(2,Int((0.16/step).rounded())))
    var rng=Stability.RandomStream(), draws=[Double]()
    for _ in 0..<64 {
      var sample=prediction
      for start in stride(from:0,to:t.count,by:block) {
        let source=rng.index(t.count-block+1)
        for k in 0..<min(block,t.count-start) {sample[start+k]+=residual[source+k]}
      }
      let extra=q.frame*Double(rng.index(10000))/10000
      if let b=solve(t.map{$0+extra},sample,indices,m.time,m.shape) {draws.append(b.time)}
    }
    guard draws.count>=48 else {return nil}
    draws.sort()
    var lo=min(draws[draws.count/20],m.time-step)
    var hi=max(draws[draws.count-1-draws.count/20],m.time+q.frame)
    // También variar el tamaño de la ventana y omitir cada región.
    for factor in [0.75,1.25] {
      let tail=t.indices.filter{t[$0]>=last-width*factor}
      guard let check=solve(t,y,tail,m.time,m.shape) else {return nil}
      lo=min(lo,check.time);hi=max(hi,check.time)
    }
    for k in 0..<4 {
      let keep=(0..<4).filter{$0 != k}
      let trace=t.indices.map{i in med(keep.map{z[$0][i]})}
      guard let check=solve(t,trace,indices,m.time,m.shape) else {return nil}
      lo=min(lo,check.time);hi=max(hi,check.time)
    }
    guard hi-lo<=max(0.30,0.3*m.time) else {return nil}
    return Anchor(value:m.time,lower:max(0,lo),upper:hi,shape:m.shape,rms:m.rms,
                  duration:width,samples:draws.count)
  }

  // Puede cambiar la amplitud entre zonas sin que cambie el ritmo. Comprobar
  // el T90 original con otra referencia final, las seis parejas de sectores
  // y ambas fases al retirar cuadros alternos. Las pruebas comparten imagen.
  static func hiddenRecovery(_ elapsed:Double,_ fitted:Double,_ shape:Double) -> Double? {
    guard elapsed.isFinite,elapsed>=0,fitted.isFinite,fitted>0,
          shape.isFinite,shape>0 else {return nil}
    return 1-pow(10,-pow(elapsed/fitted,shape))
  }

  // Criterio conservador para retirar únicamente el límite espacial.
  // Los términos pueden compartir sesgos. La suma no es una cota del error.
  static func timeSupport(_ t:[Double],_ held:Double,_ gap:Double,
                          _ crossing:Double,_ fitted:Double) -> Bool {
    guard held.isFinite,held>=0,gap.isFinite,gap>=0,crossing.isFinite,crossing>0,
          fitted.isFinite,fitted>0,let i=t.firstIndex(where:{$0>=crossing}),i>0 else {return false}
    let step=t[i]-t[i-1]
    guard step.isFinite,step>0 else {return false}
    return held+step+gap+abs(crossing-fitted)<=max(0.15,0.05*crossing)
  }

  static func contrastCheck(_ t:[Double],_ zones:[[Double]],_ q:RecoveryQuality,
                            worst:Double, gap:Double, follow:FollowUp) -> Bool {
    guard q.reportPoint,q.state == .stable,q.limitations.isEmpty,!q.rescued,
          let finger=q.identity,finger.reliable,
          t.count>=24,zones.count==4,zones.allSatisfy({$0.count==t.count}),
          let f=q.fitted,abs(q.restDifference ?? .infinity)<=0.05,
          follow.state == .consistent,follow.opticalRange<=0.05 else {return false}
    let c=q.crossing.value, margin=max(0.15,0.05*c)
    guard c>0,t[0]<=min(0.32,0.23*c),t.last!>=3*c,
          abs(f.value-c)<=0.5*margin,q.sensitivity<=0.5*margin,
          worst<=0.06,gap<=margin,abs(q.offset ?? .infinity)<=0.025 else {return false}
    guard abs(q.slope ?? .infinity)<=0.01 else {return false}
    let tail=t.indices.filter {t[$0]>=t.last!-Stability.longWindow}
    guard tail.count>=8 else {return false}
    var normalized=[[Double]]()
    for z in zones {
      let zero=med(tail.map {z[$0]})
      guard abs(zero)<=0.035,abs(z[0]-1)<1e-6 else {return false}
      normalized.append(z.map{($0-zero)/(1-zero)})
    }
    for i in 0..<3 {
      for j in i+1..<4 {
        let pair=t.indices.map {0.5*(normalized[i][$0]+normalized[j][$0])}
        let signal=T90.decreasing(pair,from:0)
        for (k,level) in Stability.levels.enumerated() {
          guard let at=Stability.crossing(signal,t,level:level),
                abs(at-q.observed[k].value)<=margin else {return false}
        }
      }
    }
    let middle=t.indices.map { i in med(normalized.map{$0[i]}) }
    let longer=T90.decreasing(middle,from:0)
    guard let extended=Stability.crossing(longer,t),abs(extended-c)<=margin*0.25 else {return false}
    for phase in 1...2 {
      let keep=[0]+Array(stride(from:phase,to:t.count,by:2))
      let signal=T90.decreasing(keep.map{middle[$0]},from:0)
      guard let at=Stability.crossing(signal,keep.map{t[$0]}),
            abs(at-c)<=margin*0.5 else {return false}
    }
    return true
  }

  static func evaluate(_ t:[Double],_ zones:[[Double]],quality q:RecoveryQuality,
                       control:[Double],amplitude:Double,worst:Double,gap:Double,
                       spatial:SpatialReview?=nil,sectorRGB:[[RGB]]?=nil) -> MotorReview? {
    guard var old=baseline(t,zones,quality:q,control:control,amplitude:amplitude,worst:worst,
                           gap:gap,spatial:spatial,sectorRGB:sectorRGB) else {return nil}
    guard q.reportPoint,q.state == .stable,q.limitations.isEmpty,!q.rescued,
          let rgb=sectorRGB,let spatial,
          let check=EndpointReview.inspect(t,zones,rgb,quality:q) else {return old}
    old.endpoint=check
    // La discordancia extrema es informativa. En la primera prueba retiró
    // una cifra correcta. Ninguna lectura previa se degrada por este aviso.
    guard old.limitsPoint else {return old}
    // No repetir el análisis de identidad con otra zona ni suplir un ajuste ausente.
    guard old.context == .timing || old.context == .limited, check.supported,
          q.crossing.value>=5,q.glareVotes != nil,!q.glareWarning,
          let fit=q.fitted,let shape=q.power,
          let fraction=hiddenRecovery(t[0],fit.value,shape),fraction<=0.10,
          contrastCheck(t,zones,q,worst:worst,gap:gap,follow:old.follow)
    else {return old}
    return MotorReview(follow:old.follow,spatial:spatial,engine:.crossing,
        context:.endpointAgreement,value:q.crossing.value,anchor:old.anchor,
        controlRange:old.controlRange,followUp:old.followUp,needed:old.needed,
        disagreement:old.disagreement,hiddenFraction:fraction,temporal:old.temporal,endpoint:check)
  }

  private static func baseline(_ t:[Double],_ zones:[[Double]],quality q:RecoveryQuality,
                       control:[Double],amplitude:Double,worst:Double,gap:Double,
                       spatial:SpatialReview?=nil,sectorRGB:[[RGB]]?=nil) -> MotorReview? {
    guard t.count>=8,t[0]>=0,t[0].isFinite,
          zip(t,t.dropFirst()).allSatisfy({$1.isFinite && $1>$0}),
          control.count==t.count, zones.count==4,
          zones.allSatisfy({$0.count==t.count && $0.allSatisfy(\.isFinite)}),
          worst.isFinite,gap.isFinite else {return nil}
    let step=med(zip(t.dropFirst(),t).map(-))
    guard step>=0.001,let range=variation(control,amplitude:amplitude) else {return nil}
    let c=q.crossing.value, free=q.fitted?.value, end=t.last!
    let follow=FollowUp.inspect(t,zones,control,amplitude:amplitude,range:range,reference:c)
    let ref=max(c,free ?? c)
    var needed=min(3*ref,ref>=5 ? 15 : 10)
    var fixed:Anchor?
    var disagreement:Double?
    func result(_ context:Context,_ engine:Engine = .none,_ value:Double?=nil) -> MotorReview {
      MotorReview(follow:follow,spatial:spatial,engine:engine,context:context,value:value,anchor:fixed,
                  controlRange:range,followUp:end,needed:needed,disagreement:disagreement)
    }
    // Una única regla de decisión por toma. El tiempo programado, el nombre
    // del archivo, la apariencia del operador y las etiquetas son inaccesibles.
    if spatial?.sparse == true {return result(.limited)}
    if let spatial,spatial.state == .uneven {
      if contrastCheck(t,zones,q,worst:worst,gap:gap,follow:follow),
         let fit=free,let shape=q.power,let hidden=hiddenRecovery(t[0],fit,shape) {
        guard timeSupport(t,spatial.heldSeconds,gap,c,fit) else {
          guard hidden<=0.10,let rgb=sectorRGB,q.glareVotes != nil,!q.glareWarning,
                let extra=TemporalReview.inspect(t,zones,rgb,crossing:c,fit:fit,gap:gap)
          else {return result(.timing)}
          var checked=extra.supported ? result(.blockAgreement,.crossing,c) : result(.timing)
          checked.temporal=extra
          checked.hiddenFraction=hidden
          return checked
        }
        // El ajuste puede impedir una promoción. No corrige el reloj ni
        // rellena los cuadros tapados por el operador.
        var checked=hidden<=0.10 ? result(.sectorAgreement,.crossing,c) : result(.uneven)
        checked.hiddenFraction=hidden
        return checked
      }
      return result(.uneven)
    }
    if follow.state == .unstable {return result(.growing)}
    if q.rescued {return result(.alternative)}
    if worst>0.10 || gap>max(0.15,0.15*c) {return result(.spatial)}
    if follow.opticalRange>0.15 {return result(.exposure)}
    if abs(q.restDifference ?? 0)>0.15 {return result(.rest)}
    if end+step<needed {return result(.short)}
    fixed=anchored(t,zones,q,step:step)
    if let a=fixed,let f=free {
      disagreement=abs(a.value-f)
      if abs(a.value-f)>max(0.15,0.10*f) {return result(.divergence)}
    }
    if q.reportPoint {return result(.confirmed,.crossing,c)}
    if let a=fixed,abs(q.offset ?? 0)<=0.03 {
      needed=max(needed,min(3*a.value,a.value>=5 ? 15 : 10))
      guard end+step>=needed else {return result(.short)}
      if free==nil, abs(a.value-c)>max(0.5,0.25*c) {return result(.divergence)}
      return result(.level,.anchored,a.value)
    }
    if let f=free, f<=end-T90.afterCrossing,abs(q.slope ?? .infinity)<0.08,
       abs(q.offset ?? .infinity)<0.10 {return result(.changing,.free,f)}
    return result(.unsupported)
  }
}

extension MotorReview {
  static let csvNames=[
    "contexto","motor_contraste","t90_contraste_s","registro_tras_retirada_s",
    "seguimiento_objetivo_s","variacion_control_fraccion","diferencia_ajustes_s",
    "t90_meseta_fija_s","sensibilidad_fija_min_s","sensibilidad_fija_max_s",
    "ventana_meseta_fija_s","forma_fija","rms_fija","replicas_fija",
    "contraste_espacial","fraccion_color_repetido","racha_color_s","resolucion_limitada",
    "comparacion_ventanas","incremento_ajuste_s","zonas_concordantes_cola","variacion_ampliada_fraccion","uso_estimacion","limites_cifra",
    "dedos_vecinos","enlace_reposo","oclusion_previa","vecinos_comprobados",
    "desplazamiento_diametros","contraste_vecino","apoyo_geometrico",
    "pausa_hasta_cruce_s","variacion_muestreo_s","variacion_sectores_s",
    "variacion_verde_s","suma_control_temporal_s","margen_temporal_s","zonas_patron_reflejo_rgb",
    "cruce_verde_s","cruce_luma_s","proyeccion_inicial_s","pausa_local_s",
    "desviacion_zonas_s","desviacion_pares_s","suma_espacial_s","suma_local_s",
    "tolerancia_local_s","cambios_antes_90","cambios_desde_90","apoyo_cruce_local",
    "t90_entre_cambios_s","entre_cambios_menos_observado_s","zonas_interpoladas",
    "tramos_rgb_interpolados","mayor_tramo_rgb_s",
    "curva_familia","curva_revision","t90_curva_experimental_s","curva_rms_bloques",
    "curva_rms_exponencial","curva_rms_final","curvas_competitivas","alerta_luz_tardia"
  ]
  static func fields(_ decision:MotorReview?,quality:RecoveryQuality?=nil) -> [String] {
    let limits=quality?.limitations.map(\.rawValue).joined(separator:"|") ?? ""
    func f(_ v:Double?) -> String {v.map{String(format:"%.6f",$0)} ?? ""}
    var identity=Array(repeating:"",count:7)
    if let v=quality?.identity {
      identity=[String(v.neighbors),v.linked ? "1":"0",v.covered ? "1":"0",
                v.neighbors==0 ? "" : (v.allChecked ? "1":"0"), f(v.displacement),
                f(v.neighborChange),v.reliable ? "1":"0"]
    }
    let h=decision?.temporal
    var check=[f(h?.run),f(h?.sampling),f(h?.sectors),f(h?.green),f(h?.total),f(h?.tolerance),
               quality?.glareVotes.map{String($0)} ?? ""]
    let local=decision?.endpoint
    check += [f(local?.green),f(local?.luma),f(local?.early),f(local?.pause),
              f(local?.zoneError),f(local?.pairError),f(local?.spaceCost),f(local?.timeCost),
              f(local?.tolerance),local.map{String($0.before)} ?? "",local.map{String($0.after)} ?? "",
              decision?.localStatus?.rawValue ?? ""]
    if let q=quality,q.reportPoint,!q.glareWarning,let r=decision?.refresh {
      check += [f(r.value),f(r.value-q.crossing.value),String(r.zones),String(r.runs),f(r.longest)]
    } else {check += Array(repeating:"",count:5)}
    if let c=decision?.curve {
      check += [c.family,c.status.rawValue,f(c.seconds),f(c.rms),f(c.simple),f(c.late),String(c.competitive)]
    } else {check += Array(repeating:"",count:7)}
    check.append(decision?.endpoint == nil ? "" : (decision?.lightConflict == true ? "1":"0"))
    guard let d=decision else {
      return Array(repeating:"",count:csvNames.count-1-identity.count-check.count)+[limits]+identity+check
    }
    let a=d.anchor
    var row: [String] = [d.context.rawValue,d.engine.rawValue,f(d.value),f(d.followUp),
                         f(d.needed),f(d.controlRange),f(d.disagreement)]
    row += [f(a?.value),f(a?.lower),f(a?.upper),f(a?.duration),f(a?.shape),
            f(a?.rms),a.map{String($0.samples)} ?? ""]
    row += [d.spatial?.state.rawValue ?? "",f(d.spatial?.repeated),f(d.spatial?.longest),
            d.spatial.map{$0.sparse ? "1":"0"} ?? ""]
    row += [d.follow.state.rawValue,f(d.follow.delta),d.follow.votes.map{String($0)} ?? "",
            f(d.follow.opticalRange),"investigacion_sin_validacion_clinica",limits]
    row += identity
    row += check
    return row
  }
}

// Para recuperaciones largas con muestras repetidas y amplitud desigual.
// Estos contrastes comparten imagen y pico. Solo comprueban el mismo T90.
// Nunca se promedian los tiempos ni se reconstruye un color no observado.
struct TemporalReview {
  let run, sampling, sectors, green, total, tolerance:Double
  var supported:Bool {total<=tolerance}

  static func inspect(_ t:[Double],_ zones:[[Double]],_ rgb:[[RGB]],
                      crossing c:Double,fit:Double,gap:Double) -> TemporalReview? {
    guard c.isFinite,c>=5,fit.isFinite,fit>0,gap.isFinite,gap>=0,
          t.count>=24,t[0].isFinite,t[0]>=0,t[0]<c,t.last!>=3*c,
          zip(t,t.dropFirst()).allSatisfy({$1.isFinite && $1>$0}),
          let j=t.firstIndex(where:{$0>=c}),j>=12,
          zones.count==4,rgb.count==4,
          zones.allSatisfy({$0.count==t.count && $0.allSatisfy(\.isFinite)}),
          rgb.allSatisfy({$0.count==t.count && $0.allSatisfy({
            $0.r.isFinite && $0.g.isFinite && $0.r>0 && $0.g>0
          })}) else {return nil}
    let tolerance=max(0.15,0.05*c)
    func distance(_ values:[Double],_ indices:[Int]) -> Double? {
      guard indices.count>=8 else {return nil}
      let times=indices.map{t[$0]}
      let v=indices.map{values[$0]}
      guard v.first!>0.1,v.last!<0.1,v.allSatisfy(\.isFinite),
            let at=Stability.crossing(T90.decreasing(v,from:0),times) else {return nil}
      return abs(at-c)
    }
    let all=Array(t.indices)
    var sectors=gap
    for z in zones {
      guard let d=distance(z,all) else {return nil}
      sectors=max(sectors,d)
    }
    let middle=t.indices.map{i in med(zones.map{$0[i]})}
    // Para cada racha idéntica conservar una sola muestra, primero al
    // principio y luego al final. Mantener siempre el pico y los tiempos.
    let color=rgb.map{$0.map{100*log(max(1,$0.g)/max(1,$0.r))}}
    var first=[0],last=[0],held=0.0,longest=0.0
    for i in 1..<t.count {
      if color.allSatisfy({abs($0[i]-$0[i-1])<1e-6}) {
        if i<=j {
          held+=t[i]-t[i-1]
          longest=max(longest,held)
        }
      } else {
        first.append(i)
        if i>1 {last.append(i-1)}
        held=0
      }
    }
    last.append(t.count-1)
    guard let early=distance(middle,first),let late=distance(middle,last) else {return nil}
    var sampling=max(early,late),green=0.0
    // Bloques temporales sin cuadros en común. Cada fase estima su propio
    // nivel final en verde y comprueba las dos diagonales por separado.
    for phase in 0...1 {
      let keep=t.indices.filter {
        let block=((t[$0]-t[0])/0.12+1e-6).rounded(.down)
        return block.truncatingRemainder(dividingBy:2)==Double(phase)
      }
      let tail=keep.filter{t[$0]>=t.last!-Stability.longWindow}
      guard tail.count>=4,let d=distance(middle,keep) else {return nil}
      sampling=max(sampling,d)
      var channels=[[Double]]()
      for z in rgb {
        let base=med(tail.map{z[$0].g})
        let amplitude=z[0].g-base
        guard amplitude>=3.5 else {return nil}
        channels.append(z.map{($0.g-base)/amplitude})
      }
      let center=t.indices.map{i in med(channels.map{$0[i]})}
      guard let deviation=distance(center,keep) else {return nil}
      green=max(green,deviation)
      for (a,b) in [(0,3),(1,2)] {
        let pair=t.indices.map{(channels[a][$0]+channels[b][$0])*0.5}
        guard let error=distance(pair,keep) else {return nil}
        green=max(green,error)
      }
    }
    let step=t[j]-t[j-1]
    let total=step+abs(c-fit)+longest+sampling+max(green,sectors)
    return TemporalReview(run:longest,sampling:sampling,sectors:sectors,green:green,
                          total:total,tolerance:tolerance)
  }
}

// Verificación de un cruce existente. La señal suavizada puede ocultar pausas
// largas del códec. Medir el soporte de color real a ambos lados del mismo T90.
struct EndpointReview {
  let observed,green,luma,early,pause,zoneError,pairError:Double
  let spaceCost,timeCost,tolerance:Double
  let before,after:Int
  var supported:Bool {
    before>=2 && after>=2 && spaceCost<=tolerance && timeCost<=tolerance
  }
  var conflict:Bool {
    let g=green-observed,y=luma-observed,p=early-observed
    let largest=abs(g)>abs(y) ? g : y
    return abs(largest)>2*tolerance && abs(p)>=0.5*tolerance && largest*p>0
  }

  // Si el pico visible se normaliza a 1, el modelo auxiliar implica
  // -log10(residuo) = (t^p - pico^p)/T90^p. No modifica el reloj ni los cortes.
  static func projection(_ times:[Double],peak:Double,shape:Double) -> Double? {
    guard times.count==3,peak.isFinite,peak>=0,shape.isFinite,shape>0,
          times.allSatisfy({$0.isFinite && $0>peak}),
          zip(times,times.dropFirst()).allSatisfy({$0<$1}) else {return nil}
    let base=pow(peak,shape)
    let estimates=zip(times,Stability.levels).map { t,level in
      pow((pow(t,shape)-base)/(-log10(1-level)),1/shape)
    }
    guard estimates.allSatisfy({$0.isFinite && $0>0}) else {return nil}
    return med(estimates)
  }

  static func inspect(_ t:[Double],_ zones:[[Double]],_ rgb:[[RGB]],
                      quality q:RecoveryQuality) -> EndpointReview? {
    guard q.observed.count==4,t.count>=12,t[0].isFinite,t[0]>=0,
          zip(t,t.dropFirst()).allSatisfy({$0<$1 && $1.isFinite}),
          zones.count==4,rgb.count==4,let fit=q.fitted?.value,fit.isFinite,fit>0,
          let power=q.power,let early=projection(q.observed.prefix(3).map(\.value),peak:t[0],shape:power),
          zones.allSatisfy({$0.count==t.count && $0.allSatisfy(\.isFinite)}),
          rgb.allSatisfy({$0.count==t.count && $0.allSatisfy({
            $0.r.isFinite && $0.g.isFinite && $0.b.isFinite
          })}) else {return nil}
    let c=q.crossing.value,margin=max(0.15,0.05*c)
    guard c.isFinite,c>t[0],let j=t.firstIndex(where:{$0>=c}),j>0,
          t.last!>c+margin else {return nil}
    let tail=t.indices.filter{t[$0]>=t.last!-Stability.longWindow}
    let local=t.indices.filter{abs(t[$0]-c)<=margin}
    guard tail.count>=5,let first=local.first,first<j,let last=local.last,last>=j else {return nil}
    var run=0.0,pause=0.0,before=0,after=0
    for i in (first+1)...last {
      if rgb.allSatisfy({$0[i].delta($0[i-1])<1e-6}) {
        run+=t[i]-t[i-1]
        pause=max(pause,run)
      } else {
        run=0
        if i<j {before+=1} else {after+=1}
      }
    }
    var zoneError=0.0,pairError=0.0
    for z in zones {
      guard let at=Stability.crossing(z,t) else {return nil}
      zoneError=max(zoneError,abs(at-c))
    }
    // Luma aproximada en RGB decodificado. Verde y luma comparten datos.
    // No se presentan como observaciones independientes ni se promedian tiempos.
    func evaluate(_ band:(RGB)->Double) -> Double? {
      let residual=rgb.map { colors -> [Double] in
        let values=colors.map(band)
        let base=med(tail.map{values[$0]})
        return values.map{$0-base}
      }
      func crossing(_ indices:[Int]) -> Double? {
        let signal=t.indices.map { i in indices.reduce(0.0){$0+residual[$1][i]} }
        let amplitude=signal[0]
        guard amplitude>=3.5*Double(indices.count) else {return nil}
        let values=signal.map{$0/amplitude}
        guard values.allSatisfy(\.isFinite),let time=Stability.crossing(values,t),
              time.isFinite else {return nil}
        return time
      }
      for i in 0..<3 {
        for k in (i+1)..<4 {
          guard let at=crossing([i,k]) else {return nil}
          pairError=max(pairError,abs(at-c))
        }
      }
      return crossing([0,1,2,3])
    }
    guard let green=evaluate({$0.g}),
          let luma=evaluate({0.299*$0.r+0.587*$0.g+0.114*$0.b}) else {return nil}
    let shared=t[j]-t[j-1]+abs(fit-c)
    return EndpointReview(observed:c,green:green,luma:luma,early:early,pause:pause,
      zoneError:zoneError,pairError:pairError,spaceCost:shared+max(zoneError,pairError),
      timeCost:shared+pause+max(abs(green-c),abs(luma-c),abs(early-c)),
      tolerance:margin,before:before,after:after)
  }
}

// Contraste del cruce usando los cambios de RGB de cada píxel. No decide
// si se admite una lectura ni cambia la zona, la retirada o la meseta.
struct RefreshReview {
  struct Pixel {
    let address,sector:Int
    let color:RGB
  }
  private struct Run {
    let pixel:Pixel, start:Int
  }
  let value:Double
  let zones:Int
  let longest:Double
  let runs:Int

  static func inspect(_ t:[Double],_ rgb:[[RGB]],_ main:T90.Curve,quality q:RecoveryQuality,
                      pixels:(Int) throws -> [Pixel]) rethrows -> RefreshReview? {
    guard q.reportPoint,q.state == .stable,!q.rescued,q.limitations.isEmpty,
          !q.glareWarning,q.glareVotes != nil,q.observed.count==4,
          t.count>=12,t[0].isFinite,t[0]>=0,
          zip(t,t.dropFirst()).allSatisfy({$0<$1 && $1.isFinite}),
          rgb.count==4,rgb.allSatisfy({$0.count==t.count && $0.allSatisfy({
            $0.r.isFinite && $0.g.isFinite && $0.b.isFinite
          })}) else {return nil}
    let c=q.crossing.value, margin=max(0.15,0.05*c)
    let duration=min(1.0,3*margin)
    guard t.indices.contains(main.peak),c.isFinite,c>t[main.peak]+margin,
          q.frame.isFinite,q.frame>0,t.last!>c+margin+T90.afterCrossing else {return nil}
    // La interpolación se limita al entorno del cruce. Los dos extremos
    // de cada tramo han de ser cambios observados, nunca un borde del disco.
    let core=t.indices.filter{abs(t[$0]-c)<=margin+0.10 && $0>main.peak+1 && t[$0]<t.last!-T90.tailSeconds-0.10}
    guard let first=core.first,let last=core.last,t[first]<c,t[last]>=c else {return nil}
    let left=max(main.peak,t.firstIndex(where:{$0>=t[first]-duration}) ?? first)
    let right=t.lastIndex(where:{$0<=t[last]+duration}) ?? last
    var previous=[Int:Run]()
    var added=Array(repeating:Array(repeating:RGB(),count:t.count),count:4)
    var count=Array(repeating:Array(repeating:0,count:t.count),count:4)
    var affected=Set<Int>(),longest=0.0,runs=0
    for i in left...right {
      var current=[Int:Run]()
      current.reserveCapacity(previous.count)
      for p in try pixels(i) {
        let z=p.sector
        guard (0..<4).contains(z),current[p.address]==nil,p.color.r.isFinite,
              p.color.g.isFinite,p.color.b.isFinite else {return nil}
        count[z][i]+=1
        guard let old=previous[p.address],old.pixel.sector==z else {
          current[p.address]=Run(pixel:p,start:-1)
          continue
        }
        let a=old.pixel.color,b=p.color
        if b.delta(a)==0 {current[p.address]=old;continue}
        current[p.address]=Run(pixel:p,start:i)
        let j=old.start
        // En RGB de 8 bits un solo nivel puede proceder del redondeo
        // de una curva continua. Un salto mayor es necesario, no suficiente.
        guard b.delta(a)>1,j>=0,j+1<i,i>first,j<last,t[i]-t[j]<=duration else {continue}
        // La variación se mide sobre la pausa completa y sin incluir
        // el salto final. Una pausa común no sirve como testigo de sí misma.
        var witnesses=0
        for s in 0..<4 where s != z && rgb[s][i-1].delta(rgb[s][j])>=0.5 {
          witnesses+=1
        }
        guard witnesses>=2 else {continue}
        let span=t[i]-t[j]
        affected.insert(z);longest=max(longest,span);runs+=1
        for k in max(first,j+1)...min(last,i-1) {
          let weight=(t[k]-t[j])/span
          let delta=RGB(r:(b.r-a.r)*weight,g:(b.g-a.g)*weight,b:(b.b-a.b)*weight)
          added[z][k]=added[z][k]+delta
        }
      }
      guard (0..<4).allSatisfy({count[$0][i]>0}) else {return nil}
      previous=current
    }
    guard affected.count>=2 else {return nil}
    var revised=rgb
    for z in 0..<4 {
      for i in first...last {
        revised[z][i]=rgb[z][i]+added[z][i]/Double(count[z][i])
      }
    }
    // Se conservan la proyección RGB, la mediana final, el filtro y el
    // cruce al 90 %. El ajuste con asíntota libre no interviene en el tiempo.
    guard let joint=try? T90.joint(revised,t,main),
          let value=Stability.crossing(Array(joint.signal[main.peak...]),Array(t[main.peak...])),
          value.isFinite,
          value>q.observed[2].value,value>=q.crossing.lower,value<=q.crossing.upper,
          abs(value-c)<=margin,abs(value-c)>=0.5*q.frame else {return nil}
    return RefreshReview(value:value,zones:affected.count,longest:longest,runs:runs)
  }
}

// Resultado de investigación. No es una segunda medición clínicamente calibrada.
struct CurveEvidence {
  enum Status:String {
    case unclear = "ventaja_insuficiente"
    case optics = "control_optico_insuficiente"
    case unstable = "tiempo_inestable"
    case support = "apoyo_experimental"
  }
  let family:String
  let rms,simple,late:Double
  let competitive:Int
  let seconds:Double
  let status:Status
}

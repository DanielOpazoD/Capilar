import Foundation

// Prueba retrospectiva de dependencia del final. Se mantiene la misma zona,
// la misma proyección y el mismo cero. No se rellena el intervalo oculto.
struct FollowUp {
  enum State:String {
    case incomplete = "insuficiente"
    case variable = "control_variable"
    case unstable = "cambio_con_ventana"
    case consistent = "sin_patron"
    var title:String {
      switch self {
      case .incomplete:return "Faltan datos para comparar las ventanas."
      case .variable:return "El control vecino varía demasiado para comparar las ventanas."
      case .unstable:return "El ajuste crece al incluir más vídeo. Revisa el tramo final."
      case .consistent:return "No se observó un aumento sostenido. Esto no confirma el tiempo."
      }
    }
  }
  let state:State
  let delta:Double?
  let votes:Int?
  let opticalRange:Double

  static func inspect(_ t:[Double],_ zones:[[Double]],_ control:[Double],
                      amplitude:Double,range:Double,reference:Double,
                      sensitivity:Double=1,minimumVotes:Int=4) -> FollowUp {
    let span=t.last!-t[0]
    let optical=T90.filter3(control)
    // Los percentiles globales pueden omitir un cambio concentrado al principio
    // de una toma larga. Contrastar también sus extremos a escala del cruce.
    let width=max(0.16,min(0.6,0.25*reference,span*0.20))
    let start=t.indices.filter{t[$0]<=t[0]+width}
    let end=t.indices.filter{t[$0]>=t.last!-width}
    let change=abs(med(start.map{optical[$0]})-med(end.map{optical[$0]}))/amplitude
    let variability=max(change,range)
    func done(_ state:State,_ delta:Double?=nil,_ votes:Int?=nil)->FollowUp {
      FollowUp(state:state,delta:delta,votes:votes,opticalRange:variability)
    }
    guard variability<=0.055*sensitivity else {return done(.variable)}
    guard span>=1.0, t.count>=24, t[0]<=0.30*reference else {return done(.incomplete)}
    let y=t.indices.map{i in med(zones.map{$0[i]})}
    let n=t.prefix(while:{$0<=t[0]+0.55*span}).count
    let m=t.prefix(while:{$0<=t[0]+0.775*span}).count
    func model(_ length:Int,_ trace:[Double])->Stability.Model? {
      let x=Array(t.prefix(length)), v=Array(trace.prefix(length))
      guard let fit=Stability.fit(x,v,initial:reference,shape:1),fit.rms<0.065,
            fit.amplitude>0.55 else {return nil}
      return fit
    }
    guard n>=12,m-n>=4,t.count-m>=4,
          let early=model(n,y),let middle=model(m,y),let late=model(t.count,y) else {
      return done(.incomplete)
    }
    let shift=late.time-early.time
    let limit=sensitivity*max(0.15,0.055*late.time)
    guard shift>=limit,middle.time-early.time>=0.10*limit,
          late.time-middle.time>=0.10*limit else {return done(.consistent,shift)}
    // El primer ajuste debe sobrestimar el residuo de color de ambas ventanas
    // posteriores. Contar la evidencia en sectores distintos, sin extrapolar T90.
    var votes=0
    for z in zones {
      guard let local=model(n,z) else {continue}
      let first=med((n..<m).map{local.prediction(t[$0])-z[$0]})
      let last=med((m..<t.count).map{local.prediction(t[$0])-z[$0]})
      if first>0.005*sensitivity*local.amplitude && last>0.015*sensitivity*local.amplitude {votes+=1}
    }
    return done(votes>=minimumVotes ? .unstable : .consistent,shift,votes)
  }
}

enum LightCaution {
  // Comprobar otra región. La incertidumbre en el pulpejo no basta.
  static func requiresRejection(_ limits:[PointLimit],control:FollowUp.State?) -> Bool {
    control == .variable && (limits.contains(.plateau) || limits.contains(.optical) || limits.contains(.repeated))
  }
}

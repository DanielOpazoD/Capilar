import Foundation

// Solo se compila con el evaluador. El resultado de la app ya está calculado.
enum PauseProbe {
  // Contraer hasta una observación por racha RGB en las cuatro zonas.
  // Se mantienen el pico, la meseta y el reloj de la medición original.
  static func bounds(_ t:[Double],_ zones:[[Double]],_ rgb:[[RGB]]) -> (Double,Double)? {
    guard t.count>=12,t[0]>=0,t[0].isFinite,
          zip(t,t.dropFirst()).allSatisfy({$1.isFinite && $0<$1}),
          zones.count==4,zones.allSatisfy({$0.count==t.count && $0.allSatisfy(\.isFinite)}),
          rgb.count==4,rgb.allSatisfy({$0.count==t.count && $0.allSatisfy({
             $0.r.isFinite && $0.g.isFinite && $0.b.isFinite
          })}) else {return nil}
    var first=[0], last=[Int]()
    for i in 1..<t.count where rgb.contains(where:{$0[i].delta($0[i-1])>=1e-6}) {
      first.append(i)
      last.append(i-1)
    }
    last.append(t.count-1)
    guard first.count>=12,first.count<t.count else {return nil}
    func time(_ keep:[Int]) -> Double? {
      let middle=keep.map { i in med(zones.map{$0[i]}) }
      return Stability.crossing(T90.decreasing(middle,from:0),keep.map{t[$0]})
    }
    guard let a=time(first), let b=time(last) else {return nil}
    return (a,b)
  }

  static func inspect(_ m:Measurement) -> [String:Any]? {
    guard let q=m.quality,q.limitations == [.repeated],!q.reportPoint,
          let d=m.motorReview,let p=m.pulp,let region=m.shot else {return nil}
    func stop(_ code:String) -> [String:Any] {["status":code]}
    let c=q.crossing.value, margin=max(0.15,0.05*c)
    guard c>=5,d.followUp>=max(15,2*c),q.state == .stable,!q.rescued,
          q.identity?.reliable==true,d.spatial?.state == .regular,
          d.follow.state == .consistent,let fit=q.fitted,let shape=q.power,let e=d.endpoint
    else {return stop("soporte")}
    guard d.follow.opticalRange<=0.015,abs(q.restDifference ?? .infinity)<=0.02,
          (q.glareVotes ?? 4)<=1,abs(q.slope ?? .infinity)<=0.01,
          abs(q.offset ?? .infinity)<=0.025 else {return stop("luz_o_reposo")}
    guard e.before>0,e.after>0,e.pause<=margin,p.spatial.longest<=margin,
          p.worst<=0.06,max(e.zoneError,e.pairError)<=1.5*margin,
          max(m.spread,q.sensitivity)<=0.5*margin,
          [fit.value,e.green,e.luma,e.early].allSatisfy({abs($0-c)<=0.5*margin}),
          let hidden=MotorReview.hiddenRecovery(m.release-m.clockStart,fit.value,shape),
          hidden<=0.10 else {return stop("discordancia")}
    let i=m.c.start-region.lowerBound
    guard i>=0 else {return stop("indices")}
    let times=m.t[m.c.start...].map{$0-m.clockStart}
    let zones=p.quadrants.map{Array($0.dropFirst(i))}
    let colors=p.sectorRGB.map{Array($0.dropFirst(i))}
    guard let (a,b)=bounds(times,zones,colors) else {return stop("sin_cruce")}
    let accepted=max(abs(a-c),abs(b-c),abs(a-b))<=margin
    return ["status":accepted ? "propuesta" : "inestable","first":a,"last":b]
  }
}

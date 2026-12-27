import Foundation

// Ajuste sobre la señal del pulpejo ya localizada. Ningún parámetro procede
// del nombre del vídeo, de la referencia de simulación o del cruce que se audita.
enum CurveCheck {
  enum Law: Equatable {
    case simple
    case power(Double)
    case mixture(Double)

    var title:String {
      switch self {
      case .simple: return "Exponencial"
      case .power: return "Potencia"
      case .mixture: return "Dos exponenciales"
      }
    }

    // Valor, derivada respecto de log(escala) y derivada respecto de la forma.
    // En la mezcla, forma es el peso de la componente lenta.
    func basis(_ l:Double, _ p:Double) -> (Double,Double,Double) {
      switch self {
      case .simple:
        let z=log(10.0)*exp(p*l), v=exp(-z)
        return (v,v*z*p,-v*z*l)
      case let .power(b):
        let z=(pow(10.0,1/b)-1)*exp(p*l)
        let v=pow(1+z,-b), a=b*v*z/(1+z)
        return (v,a*p,-a*l)
      case let .mixture(r):
        let z=log(10.0)*exp(l), fast=exp(-z), slow=exp(-z/r)
        return ((1-p)*fast+p*slow,z*((1-p)*fast+p*slow/r),slow-fast)
      }
    }

    func duration(_ scale:Double, _ p:Double) -> Double {
      guard case let .mixture(r)=self else {return scale}
      var lo=1.0,hi=r
      for _ in 0..<32 {
        let mid=(lo+hi)/2
        if basis(log(mid),p).0>0.1 {lo=mid} else {hi=mid}
      }
      return scale*(lo+hi)/2
    }
  }

  struct Model {
    let law:Law
    let scale,shape,amplitude,base:Double
    var duration:Double {law.duration(scale,shape)}
    func residual(_ t:Double)->Double {
      law.basis(log(max(t,1e-9)/scale),shape).0
    }
    func predict(_ t:Double)->Double {base+amplitude*residual(t)}
  }

  struct Candidate {
    let model:Model
    let rms:Double
    let times:[Double]
    let lateRMS:Double
  }

  // Dos parámetros no lineales. En cada iteración se eliminan amplitud y
  // nivel final por mínimos cuadrados ponderados. La asíntota queda libre.
  private static func fit(_ law:Law,_ x:[Double],_ y:[Double]) -> Model? {
    guard x.count>=20, let last=x.last,let j=y.firstIndex(where:{$0<=0.5}),j>1 else {return nil}
    let mix:Bool
    if case .mixture=law {mix=true} else {mix=false}
    var scale=max(0.1, x[j]*(mix ? 2.5 : 3.0)), p=mix ? 0.16 : 1.2
    let logX=x.map{log(max($0,1e-9))}
    var weights=Array(repeating:1.0,count:x.count)
    var terms=Array(repeating:(0.0,0.0,0.0),count:x.count)
    for step in 0..<24 {
      let logScale=log(scale)
      var w=0.0,v=0.0,vv=0.0,sy=0.0,vy=0.0,dx=0.0,dp=0.0,vx=0.0,vp=0.0
      for i in x.indices {
        let (a,b,c)=law.basis(logX[i]-logScale,p), q=weights[i]
        terms[i]=(a,b,c)
        w+=q; v+=q*a; vv+=q*a*a; sy+=q*y[i]; vy+=q*y[i]*a
        dx+=q*b; dp+=q*c; vx+=q*a*b; vp+=q*a*c
      }
      let den=w*vv-v*v
      guard den>1e-9 else {return nil}
      let a=(vy*w-sy*v)/den,b=(sy-a*v)/w
      guard a>0.2,a<6 else {return nil}
      let kx=(vx*w-dx*v)/den, kp=(vp*w-dp*v)/den
      let mx=(dx-kx*v)/w, mp=(dp-kp*v)/w
      var h=0.0,k=0.0,hk=0.0,rx=0.0,rp=0.0
      for i in x.indices {
        let (z,u,v)=terms[i],q=weights[i], r=y[i]-b-a*z
        let x1=a*(u-mx-kx*z), x2=a*(v-mp-kp*z)
        h+=q*x1*x1; k+=q*x2*x2; hk+=q*x1*x2
        rx+=q*x1*r; rp+=q*x2*r
        weights[i]=1/sqrt(1+pow(r/0.045,2))
      }
      let det=h*k-hk*hk
      guard det>1e-10,det>0.0001*h*k else {return nil}
      let d=(rx*k-rp*hk)/det, e=(rp*h-rx*hk)/det
      if step>=2,max(abs(d),abs(e))<0.0005 {
        let model=Model(law:law,scale:scale,shape:p,amplitude:a,base:b)
        let time=model.duration
        guard time>x[0],time<last,abs(b)<0.20,a<2,
              mix ? (0.015...0.50).contains(p) : (0.51...2.79).contains(p) else {return nil}
        return model
      }
      scale*=exp(max(-0.32,min(0.32,d)))
      p=mix ? max(0,min(0.6,p+max(-0.12,min(0.12,e)))) :
              max(0.5,min(2.8,p+max(-0.4,min(0.4,e))))
      guard scale>0.02,scale<3*last else {return nil}
    }
    return nil
  }

  // Se dejan fuera bloques contiguos de 0,24 s, alternando tres grupos.
  // Cada muestra se predice una vez sin usarla en el ajuste del bloque.
  // La proyección RGB, el origen y la normalización inicial son compartidos.
  static func compare(_ t:[Double],_ y:[Double]) -> [Candidate] {
    guard t.count>=36,t.count==y.count,t[0]>=0,t.last!<=40,
          zip(t,t.dropFirst()).allSatisfy({$0.isFinite && $0<$1}),
          y.allSatisfy(\.isFinite) else {return []}
    let folds=t.map{Int(($0-t[0])/0.24)%3}
    let train=(0..<3).map{ f in t.indices.filter{folds[$0] != f} }
    guard train.allSatisfy({t.count-$0.count>=6}) else {return []}
    let n=t.prefix(while:{$0<=t[0]+0.75*(t.last!-t[0])}).count
    guard n>=20, t.count-n>=6 else {return []}
    let prefix=Array(t.prefix(n)), start=Array(y.prefix(n))
    let laws:[Law]=[.simple,.power(1),.power(1.5),.power(2),.power(3),.power(4),.mixture(3),.mixture(5),.mixture(8)]
    var candidates=[Candidate]()
    for law in laws {
      guard let model=fit(law,t,y) else {continue}
      var squared=0.0,times=[Double]()
      for f in 0..<3 {
        let keep=train[f]
        guard let test=fit(law,keep.map{t[$0]},keep.map{y[$0]}) else {break}
        times.append(test.duration)
        for i in t.indices where folds[i]==f {
          let delta=test.predict(t[i])-y[i]
          squared+=delta*delta
        }
      }
      if times.count==3,let early=fit(law,prefix,start) {
        var error=0.0
        for i in n..<t.count {
          let delta=early.predict(t[i])-y[i]
          error+=delta*delta
        }
        times.append(early.duration)
        candidates.append(Candidate(model:model,rms:sqrt(squared/Double(t.count)),times:times,
                                    lateRMS:sqrt(error/Double(t.count-n))))
      }
    }
    return candidates.sorted{$0.rms<$1.rms}
  }
}

extension CurveCheck {
  // Solo se comparan familias después de verificar la identidad y cuando el
  // único límite es el desacuerdo con el exponencial. No se cambia el reloj.
  static func inspect(_ t:[Double],_ zones:[[Double]],_ rgb:[[RGB]],
                      quality q:RecoveryQuality,review:MotorReview,
                      worst:Double,gap:Double) -> CurveEvidence? {
    guard q.limitations == [.disagreement],!q.reportPoint,q.state == .stable,
          q.identity?.reliable==true,!q.rescued,q.glareVotes != nil,!q.glareWarning,
          review.spatial?.state == .regular,!review.limitsPoint,review.follow.state == .consistent,
          zones.count==4,zones.allSatisfy({$0.count==t.count && $0.allSatisfy(\.isFinite)}),
          q.observed.count==4,let end=t.last,let first=t.first else {return nil}
    let c=q.crossing.value, m=max(0.15,0.05*c)
    guard c>first, end>=2*c,first<=0.25*c else {return nil}
    let y=t.indices.map{i in med(zones.map{$0[i]})}
    let models=compare(t,y)
    guard let best=models.first,let simple=models.first(where:{$0.model.law == .simple}) else {return nil}
    let competitive=models.filter{$0.rms<=best.rms*1.10+0.00015}
    let local=EndpointReview.inspect(t,zones,rgb,quality:q)
    let green=local.map{abs($0.green-c)} ?? .infinity
    let optical=review.follow.opticalRange<=0.015 && abs(q.restDifference ?? .infinity)<=0.03 &&
      worst<=0.06 && gap<=0.5*m && green<=m && local?.conflict==false
    let predictive=best.model.law != .simple && best.rms<=0.75*simple.rms &&
      competitive.allSatisfy{$0.rms<=0.01 && $0.lateRMS<=0.01}
    let robust=competitive.allSatisfy { entry in
      let model=entry.model
      return abs(model.base)<=0.025*model.amplitude && 1-model.residual(first)<=0.05 &&
        abs(model.duration-c)<=0.5*m && entry.times.allSatisfy{abs($0-c)<=m}
    }
    return CurveEvidence(family:best.model.law.title,rms:best.rms,simple:simple.rms,
          late:best.lateRMS,competitive:competitive.count,seconds:best.model.duration,
          status:!predictive ? .unclear : !optical ? .optics : !robust ? .unstable : .support)
  }
}

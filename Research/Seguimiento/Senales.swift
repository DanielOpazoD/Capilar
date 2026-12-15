import Foundation

@main struct Signals {
  struct Random {
    var state:UInt64
    mutating func uniform()->Double {
      state=state &* 6364136223846793005 &+ 1442695040888963407
      return (Double(state>>32)+0.5)/4294967296
    }
    mutating func normal()->Double {
      sqrt(-2*log(uniform()))*cos(2*Double.pi*uniform())
    }
  }
  static func main() {
    let dev=CommandLine.arguments.contains("--dev")
    let factor=CommandLine.arguments.contains("--menor") ? 0.8 :
              CommandLine.arguments.contains("--mayor") ? 1.2 : 1.0
    let votesNeeded=CommandLine.arguments.contains("--tres") ? 3 : 4
    var rng=Random(state:dev ? 84719582:73928291)
    print("familia,luz,objetivo,registro,oculto,frecuencia,ruido,cruce,estado,incremento,votos")
    for family in ["simple","mixta","potencia"] {
      for light in ["fija","deriva"] {
        for _ in 0..<(dev ? 500:1200) {
          let target=0.3+7.7*rng.uniform()
          let rate=Double([20,25,30,36][Int(4*rng.uniform())])
          let duration=(0.8+2.4*rng.uniform())*target
          let offset=rng.uniform()/rate
          let hidden=rng.uniform()*0.30
          let shape=0.85+0.85*rng.uniform()
          let fraction=0.12+0.17*rng.uniform(), slow=3+5*rng.uniform()
          let sd=0.003+0.017*rng.uniform()
          let amount=light=="fija" ? 0:(rng.uniform()-0.5)*0.5
          let center=0.25+0.5*rng.uniform()
          let exponent=1.2+rng.uniform()
          func mixture(_ x:Double)->Double {
            (1-fraction)*exp(-x)+fraction*exp(-x/slow)
          }
          var lo=0.0,hi=60.0
          for _ in 0..<55 {
            let mid=(lo+hi)*0.5
            if mixture(mid)>0.10 {lo=mid} else {hi=mid}
          }
          func level(_ x:Double)->Double {
            if family=="simple" {return pow(10,-pow(x,shape))}
            if family=="mixta" {return mixture(x*hi)}
            return pow(1+(pow(10,1/exponent)-1)*pow(x,shape),-exponent)
          }
          precondition(abs(level(1)-0.1)<1e-9)
          let n=Int((duration-offset)*rate)
          let t=(0...n).map{Double($0)/rate}.filter{$0+offset>=hidden}
          let meta=[family,light,String(target-offset),String(duration),String(hidden),String(rate),String(sd)]
          func missing(){print((meta+["","sin_cruce","",""]).joined(separator:","))}
          guard t.count>=12 else {missing();continue}
          var control=[Double]()
          var z=Array(repeating:[Double](),count:4)
          for x in t {
            let drift=amount*tanh(5*(x/duration-center))
            let shared=sd*rng.normal()/sqrt(2)
            control.append(drift+sd*rng.normal())
            let y=level((x+offset)/target)+drift+shared
            for k in 0..<4 {z[k].append(y+sd*rng.normal()/sqrt(2))}
          }
          let tail=t.indices.filter{t[$0]>=t.last!-0.38}
          let base=z.map{q in med(tail.map{q[$0]})}
          let amp=(0..<4).map{z[$0][0]-base[$0]}
          guard amp.min()!>0.25 else {missing();continue}
          for k in 0..<4 {
            let v=z[k].map{($0-base[k])/amp[k]}
            z[k]=T90.temporal(v,t,0)
          }
          let y=t.indices.map{i in med(z.map{$0[i]})}
          guard let c=Stability.crossing(T90.decreasing(y,from:0),t),
                c-t[0]>=0.22,t.last!-c>=T90.afterCrossing else {missing();continue}
          let a=med(amp)
          let v=MotorReview.variation(control,amplitude:a)!
          let d=FollowUp.inspect(t,z,control,amplitude:a,range:v,reference:c,
                                 sensitivity:factor,minimumVotes:votesNeeded)
          let diff=d.delta.map{String($0)} ?? ""
          let votes=d.votes.map{String($0)} ?? ""
          print((meta+[String(c),d.state.rawValue,diff,votes]).joined(separator:","))
        }
      }
    }
  }
}

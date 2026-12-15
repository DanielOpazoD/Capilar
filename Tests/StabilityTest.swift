import Foundation

@main
struct StabilityTest {
  static func main() {
    func test(_ until:Double,_ power:Double=1,_ hidden:Double=0,
              _ rest:Double?=nil,_ rescue:Bool=false) -> RecoveryQuality {
      let t=(0...Int((until-hidden)*30)).map { hidden+Double($0)/30 }
      let values=t.map {pow(10,-pow($0/3.0,power))}
      let tail=med(t.indices.filter{t[$0]>=t.last!-0.38}.map{values[$0]})
      let z=values.map{($0-tail)/(values[0]-tail)}
      return Stability.evaluate(t,Array(repeating:z,count:4),startFrame:1/30.0,
                                restDifference:rest,rescued:rescue)!
    }
    let full=test(9)
    precondition(full.limitations.isEmpty)
    precondition(test(9,1,0,0.4).limitations == [.rest])
    precondition(test(9,1,0,nil,true).limitations == [.alternative])
    let multiple=test(3,1,0,0.4)
    precondition(multiple.limitations.contains(.duration) && multiple.limitations.contains(.rest))
    precondition(multiple.limitations.contains(.disagreement))
    precondition(full.state == .stable && full.reportPoint)
    precondition(full.stableFrom!>full.crossing.value && full.stableFrom!<9)
    precondition(full.replicates==64 && full.fitReplicates>=48)
    let fields=RecoveryQuality.fields(full,clock:1)
    precondition(fields.count==RecoveryQuality.csvNames.count &&
                 fields==RecoveryQuality.fields(test(9),clock:1))
    precondition(RecoveryQuality.fields(nil,clock:0).allSatisfy{$0.isEmpty})
    precondition(test(9,1,0,0.4).state == .uncertain)
    precondition(test(9,1,0,0.4).crossing.value==full.crossing.value)
    precondition(!test(9,1,0,nil,true).reportPoint)
    let limited=test(6,1.7,0.10)
    precondition(!limited.reportPoint && limited.stableFrom==nil)
    // El reposo coincidente no acorta el seguimiento si hay una cola oculta.
    let matched=test(6.5,1.7,0.10,-0.06)
    precondition(!matched.reportPoint && matched.stableFrom==nil)
    for p in [0.85,1,1.7] {
      let a=test(3,p),b=test(9,p),c=test(9,p,0.25)
      for q in [a,b,c] {
        guard let fit=q.fitted else {preconditionFailure("Falta ajuste")}
        precondition(abs(fit.value-3)<0.01 && fit.lower<3 && fit.upper>3)
        precondition(abs(q.power!-p)<0.01)
        precondition(q.observed.count==4 && zip(q.observed,q.observed.dropFirst()).allSatisfy{$0.value<$1.value})
        for x in q.observed {precondition(x.lower>=0 && x.lower<x.value && x.value<x.upper)}
      }
      precondition(a.state == .changing && !a.reportPoint && a.stableFrom==nil)
      precondition(a.crossing.value<b.crossing.value && c.crossing.value>b.crossing.value)
      precondition(a.crossing.upper>=b.crossing.value)
    }
    let t=(0...150).map { Double($0)/30 + (Double($0%3)*0.001) }
    let good=Array(repeating:t.map {pow(10,-$0/1.5)},count:4)
    let q=Stability.evaluate(t,good,startFrame:0.04)!
    precondition(abs(q.fitted!.value-1.5)<0.01)
    func reject(_ x:[Double],_ zones:[[Double]],_ frame:Double=0.04) {
      precondition(Stability.evaluate(x,zones,startFrame:frame)==nil)
    }
    var broken=t
    broken[20]=broken[19]
    reject(broken,good)
    reject(t,good,0)
    reject(t,Array(good.prefix(3)))
    reject([],[])
    reject(t,Array(repeating:Array(repeating:1.0,count:t.count),count:4))
    var bad=good
    bad[2][17] = .nan
    reject(t,bad)
    print("Estabilidad, inicio oculto, ajuste, intervalos y datos inválidos correctos.")
  }
}

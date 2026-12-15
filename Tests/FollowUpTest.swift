import Foundation

@main struct FollowUpTest {
  static func diagnose(_ signal:[Double],_ seconds:[Double],variable:Bool=false) -> FollowUp {
    let base=med(signal.suffix(10).map{$0})
    let y=signal.map{($0-base)/(signal.first!-base)}
    let end=Stability.crossing(T90.decreasing(y,from:0),seconds)!
    let control=seconds.indices.map{variable && $0<10 ? 0.20:0}
    return FollowUp.inspect(seconds,Array(repeating:y,count:4),control,amplitude:1,
                            range:0.01,reference:end)
  }
  static func main() {
    let t=(0...180).map{Double($0)/30}
    let y=t.map{pow(10,-$0/3)}
    let first=diagnose(y,t)
    precondition(first.state == .consistent && abs(first.delta!)<0.01)
    precondition(diagnose(y,t,variable:true).state == .variable)
    let short=(0...18).map{Double($0)/30}
    precondition(diagnose(short.map{pow(10,-$0/0.4)},short).state == .incomplete)
    let mixed=t.map{0.78*exp(-1.4*$0)+0.22*exp(-0.22*$0)}
    let check=diagnose(mixed,t)
    precondition(check.state == .unstable && check.votes==4 && check.delta!>0.15)
    print("Ventanas, deriva concentrada al inicio, insuficiencia y cambio reproducible correctos.")
  }
}

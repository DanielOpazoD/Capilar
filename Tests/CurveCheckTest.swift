import Foundation

@main struct CurveCheckTest {
  static func main() {
    typealias Law = CurveCheck.Law
    let t=(0...720).map {Double($0)/30}
    let experiments:[(Law,Double)]=[(.simple,1.3),(.power(2),1.5),(.mixture(5),0.15)]
    for (law,p) in experiments {
      let trueT=4.0
      let scale=trueT/law.duration(1,p)
      let model=CurveCheck.Model(law:law,scale:scale,shape:p,amplitude:1,base:0)
      precondition(abs(model.residual(trueT)-0.10)<1e-8)
      let y=t.map{model.predict($0)}
      for factor in [1.0,1.3] {
        let results=CurveCheck.compare(t.map{$0*factor},y)
        guard let winner=results.first else {fatalError("Ninguna curva")}
        precondition(winner.model.law==law && winner.rms<0.001 && winner.lateRMS<0.001)
        precondition(abs(winner.model.duration-factor*trueT)<0.01)
        precondition(winner.times.count==4 && winner.times.allSatisfy{abs($0-factor*trueT)<0.01})
      }
      let cut=t.indices.filter{t[$0]<0.8*trueT}
      let incomplete=CurveCheck.compare(cut.map{t[$0]},cut.map{y[$0]})
      precondition(!incomplete.contains{$0.model.law==law})
    }
    let numbers=t.map{exp(-$0)}
    precondition(CurveCheck.compare(t,Array(repeating:1,count:t.count)).isEmpty)
    precondition(CurveCheck.compare(t,Array(numbers.dropLast())).isEmpty)
    precondition(CurveCheck.compare([0,1],[1,0]).isEmpty)
    for invalid in [0.0,.nan,.infinity,-1] {
      var x=t
      x[1]=invalid
      precondition(CurveCheck.compare(x,numbers).isEmpty)
    }
    var y=numbers
    y[42] = .nan
    precondition(CurveCheck.compare(t,y).isEmpty)
    let z=t.map{pow(1+(sqrt(10)-1)*pow($0/4,1.5),-2)}
    let zones=Array(repeating:z,count:4)
    let colors=Array(repeating:z.map { RGB(r:110+2*$0,g:95+30*$0,b:70+20*$0) },count:4)
    var q=Stability.evaluate(t,zones,startFrame:1.0/30,restDifference:0.0)!
    q.identity=FingerReview(neighbors:1,linked:true,covered:true,allChecked:true,displacement:0.05,neighborChange:0.2)
    q.glareVotes=0
    let steady=SpatialReview(state:.regular,repeated:0,longest:0,sparse:false)
    let review=MotorReview.evaluate(t,zones,quality:q,control:t.map{_ in 1.0},amplitude:24,
                        worst:0.01,gap:0,spatial:steady,sectorRGB:colors)!
    func evaluate() -> CurveEvidence? {
      CurveCheck.inspect(t,zones,colors,quality:q,review:review,worst:0.01,gap:0)
    }
    precondition(evaluate()?.status == .support)
    let observed=q.crossing.value
    q.identity?.conflict = .active
    precondition(evaluate()==nil)
    q.identity?.conflict=nil
    q.glareVotes=3
    precondition(evaluate()==nil)
    q.glareVotes=0
    q.limitations.append(.plateau)
    precondition(evaluate()==nil && observed==q.crossing.value && !q.reportPoint)
    func alert(_ optical:Double,_ green:Double,_ luma:Double,_ early:Double) -> Bool {
      let f=FollowUp(state:.consistent,delta:nil,votes:nil,opticalRange:optical)
      let e=EndpointReview(observed:4,green:green,luma:luma,early:early,pause:0,
            zoneError:0,pairError:0,spaceCost:0,timeCost:0,tolerance:0.2,before:3,after:3)
      return MotorReview(follow:f,spatial:steady,engine:.crossing,context:.confirmed,
              value:4,anchor:nil,controlRange:0,followUp:24,needed:10,disagreement:nil,endpoint:e).lightConflict
    }
    precondition(alert(0.03,3.8,3.7,4) && alert(0.03,3.8,4,3.7))
    precondition(!alert(0.01,3.8,3.7,3.7) && !alert(0.03,4,3.7,3.7) && !alert(0.03,3.8,4,4))
    print("Curvas, escalado de tiempo, recorte, veto de reflejo, identidad y luz correctos.")
  }
}

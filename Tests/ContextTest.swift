import Foundation

@main struct ContextTest {
  static func main() {
    func example(_ stop:Double,_ hidden:Double=0,_ trend:Double=0,_ exponent:Double=1,
                 light:Double=0,rest:Double?=nil,worst:Double=0.03,
                 rescued:Bool=false) -> MotorReview {
      let n=Int((stop-hidden)*30)
      let t=(0...n).map{hidden+Double($0)/30}
      let signal=t.map{pow(10,-pow($0/2.0,exponent))+max(0,$0-stop+1)*trend}
      let b=med(t.indices.filter{t[$0]>=stop-0.38}.map{signal[$0]})
      let y=signal.map{($0-b)/(signal[0]-b)}
      let zones=Array(repeating:y,count:4)
      let q=Stability.evaluate(t,zones,startFrame:1/30.0,restDifference:rest,rescued:rescued)!
      let control=t.map{light*$0/stop}
      return MotorReview.evaluate(t,zones,quality:q,control:control,amplitude:10,worst:worst,gap:0.02)!
    }
    let full=example(9)
    precondition(full.engine == .crossing && full.context == .confirmed)
    precondition(abs(full.value!-2)<0.02)
    precondition(abs(full.anchor!.value-2)<0.005)
    precondition(full.anchor!.samples>=48)
    let late=example(9,0.25)
    precondition(late.engine == .anchored && late.context == .level)
    precondition(abs(late.value!-2)<0.005 && late.anchor!.lower<2 && late.anchor!.upper>2)
    let changing=example(9,0.20,0.04)
    precondition(changing.engine == .free && changing.anchor==nil)
    precondition(abs(changing.value!-2)<0.09)
    let short=example(3.5,0.15)
    precondition(short.context == .short && short.anchor==nil && short.value==nil)
    precondition(example(9,light:4).context == .exposure)
    precondition(example(9,rest:-0.5).context == .rest)
    precondition(example(9,worst:0.14).context == .spatial)
    precondition(example(9,rescued:true).context == .alternative)
    precondition(full.pointLimits.isEmpty)
    precondition(example(9,light:4).pointLimits.contains(.optical))
    // Misma curva normalizada, amplitud desigual. Solo se puede levantar
    // el límite espacial cuando la geometría y las perturbaciones lo apoyan.
    let times=(0...300).map{Double($0)/30}
    let raw=times.map{pow(10,-pow($0/2.0,1.5))}
    let traces=Array(repeating:raw,count:4)
    var quality=Stability.evaluate(times,traces,startFrame:1.0/30,restDifference:0.01)!
    let uneven=SpatialReview(state:.uneven,repeated:0,longest:0,sparse:false)
    let sparse=SpatialReview(state:.uneven,repeated:0.65,longest:0.3,sparse:true)
    func confirm(_ z:[[Double]],_ review:SpatialReview=uneven) -> MotorReview {
      MotorReview.evaluate(times,z,quality:quality,control:times.map{_ in 1.0},
                           amplitude:12,worst:0.02,gap:0.03,spatial:review)!
    }
    precondition(quality.reportPoint && confirm(traces).limitsPoint)
    var finger=FingerReview(neighbors:1)
    finger.linked=true;finger.covered=true;finger.displacement=0.03;finger.neighborChange=0.5
    quality.identity=finger
    precondition(MotorReview.hiddenRecovery(0,2,1)==0)
    precondition(MotorReview.hiddenRecovery(0.3,1.355,1.87)!>0.10)
    precondition(MotorReview.hiddenRecovery(0,0,1)==nil)
    precondition(MotorReview.hiddenRecovery(.nan,1,1)==nil)
    let supported=confirm(traces)
    precondition(supported.hiddenFraction==0)
    precondition(supported.context == .sectorAgreement && !supported.limitsPoint)
    precondition(supported.value==quality.crossing.value)
    // Inyectar la misma pausa antes y después de la mitad. Solo la tardía
    // afecta a repeated. Las dos cuentan para decidir si se permite una cifra.
    for start in [7,40] {
      var stalled=raw
      for i in start..<(start+6) {stalled[i]=stalled[start-1]}
      let seen=SpatialReview.evaluate(times,Array(repeating:stalled,count:4),peak:0,
                                      end:60,amplitude:1,window:0.38,discs:{nil})
      precondition(abs(seen.heldSeconds-0.20)<1e-6)
      precondition((seen.repeated>0)==(start==40))
      var flagged=uneven
      flagged.heldSeconds=seen.heldSeconds
      let rejected=confirm(traces,flagged)
      precondition(rejected.context == .timing && rejected.limitsPoint)
    }
    precondition(MotorReview.timeSupport([0,0.94,1.01],0.02,0.02,1,1.02))
    precondition(!MotorReview.timeSupport([0,0.80,1.01],0,0,1,1))
    precondition(!MotorReview.timeSupport(times,.nan,0,1,1))
    precondition(!MotorReview.timeSupport(times,0.05,0.04,1,1.04))
    precondition(confirm(traces,sparse).limitsPoint)
    let delayed=times.map{pow(10,-pow($0/2.8,1.5))}
    precondition(confirm([raw,raw,delayed,delayed]).limitsPoint)
    quality.identity?.allChecked=false
    precondition(confirm(traces).limitsPoint)
    quality.identity=finger
    quality.identity?.conflict = .active
    precondition(confirm(traces).limitsPoint)
    quality.identity=finger
    quality.reportPoint=false
    precondition(confirm(traces).limitsPoint)
    let csv=MotorReview.fields(late)
    precondition(csv.count==MotorReview.csvNames.count && csv==MotorReview.fields(example(9,0.25)))
    precondition(MotorReview.fields(nil).allSatisfy{$0.isEmpty})
    precondition(MotorReview.fields(short)[2].isEmpty)
    precondition(MotorReview.variation([0,0,0,0,.nan,0,0,0],amplitude:10)==nil)
    // La zona vecina nunca corrige la señal. Una variación pequeña
    // puede cambiar el diagnóstico de luz, pero no el tiempo calculado.
    precondition(late.value==example(9,0.25,light:0.5).value)
    print("Motores · cruce, asíntota libre, meseta fija, abstenciones y exportación correctos.")
  }
}

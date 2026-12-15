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

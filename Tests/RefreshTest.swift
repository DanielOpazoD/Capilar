import Foundation

@main struct RefreshTest {
  typealias Pixel = RefreshReview.Pixel
  struct Trial {
    let t:[Double],rgb:[[RGB]],samples:[[Pixel]],curve:T90.Curve
    var q:RecoveryQuality
    var check:RefreshReview? { RefreshReview.inspect(t,rgb,curve,quality:q) {samples[$0]} }
  }

  // La pausa se genera antes del muestreo. El tiempo de referencia se
  // desplaza con la pausa real y se conserva en una retención de vídeo.
  static func trial(_ target:Double, _ hz:Int, _ period:Int, pause:Double=0,
                    irregular:Bool=false) throws -> Trial {
    let t=(0...Int(max(12,4*target)*Double(hz))).map { j -> Double in
      (Double(j)+(irregular && j%2==1 ? 0.2 : 0))/Double(hz)
    }
    let channels=4
    var rgb=Array(repeating:[RGB](),count:4),samples=[[Pixel]]()
    for i in t.indices {
      var pixels=[Pixel]()
      for s in 0..<4 {
        var total=RGB()
        for k in 0..<channels {
          let phase=(s+k)%period
          let j=max(0,i-(i+phase)%period)
          let instant=t[j]-min(pause,max(0,t[j]-target+0.08))
          let x=pow(10.0,-pow(instant/target,1.45))
          let color=RGB(r:145+3*x,g:98+36*x,b:82+18*x)
          total=total+color
          pixels.append(Pixel(address:s*channels+k,sector:s,color:color))
        }
        rgb[s].append(total/Double(channels))
      }
      samples.append(pixels)
    }
    let curve=T90.Curve(peak:0,end:t.firstIndex(where:{$0>=target})!,baseline:0,amp:25,values:[])
    let joint=try T90.joint(rgb,t,curve)
    // Se aísla el mecanismo temporal de la decisión de aceptar una cifra.
    let cuts=Stability.levels.map { fraction -> TimeBand in
      let c=Stability.crossing(joint.signal,t,level:fraction)!
      return TimeBand(value:c,rawLower:c*0.8,rawUpper:c*1.2,scale:1)
    }
    let q=RecoveryQuality(state:.stable,stableFrom:t.last!,reportPoint:true,
        observed:cuts,fitted:nil,slope:0,offset:0,power:nil,error:nil,
        frame:t[1],sensitivity:0,restDifference:0,cuts:2,replicates:72,fitReplicates:72,
        rescued:false,glareVotes:0)
    return Trial(t:t,rgb:rgb,samples:samples,curve:curve,q:q)
  }

  static func main() throws {
    var checks=0,adjusted=0,baseline=0.0,alternative=0.0
    for hz in [20,30,36] {
      for target in [1.0,2.0,3.0,5.0,7.0] {
        for irregular in [false,true] {
          for pause in [0.0,0.10,0.25,0.50,0.85] {
            let actual=try trial(target,hz,1,pause:pause,irregular:irregular)
            precondition(actual.check==nil)
            checks+=1
          }
          for period in [3,4,6] {
            let held=try trial(target,hz,period,irregular:irregular)
            let before=abs(held.q.crossing.value-target)
            let after=abs((held.check?.value ?? held.q.crossing.value)-target)
            if let u=held.check {
              precondition(u.zones>=2 && u.runs>0 && u.longest<=1)
              precondition(after<before)
              adjusted+=1
            }
            baseline+=before
            alternative+=after
          }
        }
      }
    }
    print("Sin adelantos en",checks,"curvas continuas o con pausa común.")
    print("Retenciones por grupos de píxeles",adjusted,"de 90. EAM",baseline/90,alternative/90)
    precondition(adjusted>0 && alternative<baseline)
    var v=try trial(2,30,4)
    precondition(v.check != nil)
    let frozen=v
    v.q.reportPoint=false
    precondition(v.check==nil)
    v=frozen
    v.q.glareVotes=3
    precondition(v.check==nil)
    v=frozen
    var invalid=v.t
    invalid[7]=invalid[6]
    precondition(RefreshReview.inspect(invalid,v.rgb,v.curve,quality:v.q){v.samples[$0]}==nil)
    precondition(RefreshReview.inspect(v.t,v.rgb,v.curve,quality:v.q){_ in []}==nil)
    // No enlazar un píxel que abandona el disco ni otro que cambia de zona.
    precondition(RefreshReview.inspect(v.t,v.rgb,v.curve,quality:v.q){ i in
      v.samples[i].map {Pixel(address:$0.address+16*i,sector:$0.sector,color:$0.color)}
    }==nil)
    precondition(RefreshReview.inspect(v.t,v.rgb,v.curve,quality:v.q){ i in
      v.samples[i].map {Pixel(address:$0.address,sector:($0.sector+i)%4,color:$0.color)}
    }==nil)
  }
}

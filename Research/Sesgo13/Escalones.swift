import Foundation

// Ensayo adverso del cálculo aislado. Se fuerza la elegibilidad para poder
// detectar una corrección espuria incluso si el motor completo se abstendría.
@main struct Escalones {
  struct Group:Codable {
    var casos=0, cambios=0, mejoran=0, empeoran=0, fueraAntes=0, fueraDespues=0, nuevos=0
    var sumaAbsolutaAntes=0.0, sumaAbsolutaDespues=0.0, maxAdelanto=0.0
    mutating func include(_ a:Double,_ b:Double,_ target:Double) {
      func fails(_ t:Double)->Bool {
        max(abs(t-target),abs((100*t).rounded()/100-target))>max(0.15,0.05*target)
      }
      casos+=1
      if a != b {cambios+=1}
      if abs(b-target)<abs(a-target) {mejoran+=1}
      if abs(b-target)>abs(a-target) {empeoran+=1}
      if fails(a) {fueraAntes+=1}
      if fails(b) {fueraDespues+=1;if !fails(a) {nuevos+=1}}
      sumaAbsolutaAntes+=abs(a-target)
      sumaAbsolutaDespues+=abs(b-target)
      maxAdelanto=max(maxAdelanto,a-b)
    }
  }

  static func simulate(_ target:Double,_ hz:Int,_ span:Int,_ pause:Double,
                       _ power:Double,_ gain:Double)throws->(Double,Double) {
    let t=(0...Int((4*target+pause+1)*Double(hz))).map{Double($0)/Double(hz)}
    let count=24
    var rgb=Array(repeating:[RGB](),count:4)
    var pixels=[[RefreshReview.Pixel]]()
    for i in t.indices {
      var frame=[RefreshReview.Pixel]()
      for zone in 0..<4 {
        var sum=RGB()
        for p in 0..<count {
          let index=max(0,i-(i+p+zone)%span)
          let at=t[index]-min(pause,max(0,t[index]-target+0.08))
          let x=pow(10.0,-pow(at/target,power))
          let offset=Double((p*7+zone*3)%count)/Double(count)
          let value=RGB(r:(140+offset+gain*0.15*x).rounded(),
                        g:(95+offset+gain*x).rounded(),b:(78+offset+gain*0.6*x).rounded())
          sum=sum+value
          frame.append(.init(address:zone*count+p,sector:zone,color:value))
        }
        rgb[zone].append(sum/Double(count))
      }
      pixels.append(frame)
    }
    let peak=100*log((95+gain)*140/(95*(140+0.15*gain)))
    let main=T90.Curve(peak:0,end:t.firstIndex(where:{$0>=target+pause})!,baseline:0,amp:peak,values:[])
    let signal=try T90.joint(rgb,t,main).signal
    let cuts=Stability.levels.map { l -> TimeBand in
      let a=Stability.crossing(signal,t,level:l)!
      return TimeBand(value:a,rawLower:0.75*a,rawUpper:1.25*a,scale:1)
    }
    let q=RecoveryQuality(state:.stable,stableFrom:t.last!,reportPoint:true,observed:cuts,
        fitted:nil,slope:0,offset:0,power:nil,error:nil,frame:t[1],sensitivity:0,
        restDifference:0,cuts:2,replicates:72,fitReplicates:72,rescued:false,glareVotes:0)
    let r=RefreshReview.inspect(t,rgb,main,quality:q){pixels[$0]}
    return (q.crossing.value,r?.value ?? q.crossing.value)
  }

  static func main() throws {
    var results=[String:Group]()
    for frames in [1,4] {
      for pause in [0.0,0.10,0.25,0.50] {
        let key="cada_"+String(frames)+"_pausa_"+String(pause)
        for hz in [20,30,36] {
          for target in [1.0,2,3,5,7] {
            for power in [1.2,1.7] {
              for gain in [15.0,30] {
                let (a,b)=try simulate(target,hz,frames,pause,power,gain)
                results[key,default:Group()].include(a,b,target+pause)
              }
            }
          }
        }
      }
    }
    let encoder=JSONEncoder()
    encoder.outputFormatting=[.prettyPrinted,.sortedKeys]
    print(String(decoding:try encoder.encode(results),as:UTF8.self))
  }
}

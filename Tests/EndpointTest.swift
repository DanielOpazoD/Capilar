import Foundation

@main struct EndpointTest {
  static func main() {
    for p in [0.85,1.0,1.7] {
      for zero in [0.0,0.11,0.3] {
        let times=[0.50,0.63,0.80].map { x in
          pow(pow(zero,p)-log10(1-x)*pow(6.0,p),1/p)
        }
        let projected=EndpointReview.projection(times,peak:zero,shape:p)!
        precondition(abs(projected-6)<1e-8)
      }
    }
    for invalid:[Double] in [[],[1,.nan,2],[1,1,2],[1,3,2]] {
      precondition(EndpointReview.projection(invalid,peak:0,shape:1)==nil)
    }
    precondition(EndpointReview.projection([1,2,3],peak:0,shape:0)==nil)
    let t=(0...600).map{Double($0)/30}
    let values=t.map{pow(10.0,-pow($0/6,1.45))}
    let zones=Array(repeating:values,count:4)
    func sample(_ x:Double) -> RGB {RGB(r:121+3*x,g:101+23*x,b:95+11*x)}
    let rgb=Array(repeating:values.map(sample),count:4)
    var q=Stability.evaluate(t,zones,startFrame:1.0/30,restDifference:0.01)!
    q.identity=FingerReview(neighbors:2,linked:true,covered:true,displacement:0.04)
    q.glareVotes=0
    let code=SpatialReview(state:.uneven,repeated:0.56,longest:0.3,sparse:true,heldSeconds:1.8)
    func review(_ colors:[[RGB]],_ spatial:SpatialReview) -> MotorReview {
      MotorReview.evaluate(t,zones,quality:q,control:t.map{_ in 1.0},amplitude:18,
             worst:0.01,gap:0,spatial:spatial,sectorRGB:colors)!
    }
    func inspect(_ c:[[RGB]]) -> EndpointReview? {EndpointReview.inspect(t,zones,c,quality:q)}
    let exact=inspect(rgb)!
    precondition(exact.supported && !exact.conflict && exact.pause==0)
    precondition(abs(exact.green-6)<0.001 && abs(exact.luma-6)<0.001)
    precondition(inspect([])==nil)
    var corrupted=rgb
    corrupted[0][21].b = .nan
    precondition(inspect(corrupted)==nil)
    precondition(inspect(Array(repeating:Array(repeating:sample(0),count:t.count),count:4))==nil)
    var badTime=t
    badTime[20]=badTime[19]
    precondition(EndpointReview.inspect(badTime,zones,rgb,quality:q)==nil)

    // Una pausa fuera del cruce y otra dentro, de la misma duración total.
    func freeze(_ range:ClosedRange<Int>) -> [[RGB]] {
      var colors=rgb
      for i in range {
        for k in 0..<4 {colors[k][i]=colors[k][range.lowerBound-1]}
      }
      return colors
    }
    let outside=freeze(114...130),inside=freeze(172...188)
    let checked=review(outside,code)
    precondition(checked.context == .endpointAgreement && !checked.limitsPoint)
    precondition(checked.value==q.crossing.value && checked.endpoint!.supported)
    precondition(!inspect(inside)!.supported && review(inside,code).limitsPoint)
    q.glareVotes=3
    precondition(review(outside,code).limitsPoint)
    q.glareVotes=0
    q.identity?.allChecked=false
    precondition(review(outside,code).limitsPoint)
    q.identity?.allChecked=true
    var discordant=rgb
    discordant[2]=t.map{sample(pow(10.0,-pow($0/8,1.45)))}
    precondition(review(discordant,code).limitsPoint)

    let regular=SpatialReview(state:.regular,repeated:0.3,longest:0.1,sparse:false)
    let slow=Array(repeating:discordant[2],count:4)
    // El otro canal por sí solo no cambia el tipo de presentación.
    precondition(!review(slow,regular).limitsPoint)
    var altered=q.observed
    for k in 0..<3 {
      let at=altered[k].value*1.10
      altered[k]=TimeBand(value:at,rawLower:at-0.1,rawUpper:at+0.1,scale:1)
    }
    let alteredQ=RecoveryQuality(state:.stable,stableFrom:q.stableFrom,reportPoint:true,
      observed:altered,fitted:q.fitted,slope:q.slope,offset:q.offset,power:q.power,error:q.error,
      frame:q.frame,sensitivity:q.sensitivity,restDifference:q.restDifference,cuts:q.cuts,
      replicates:q.replicates,fitReplicates:q.fitReplicates,rescued:false,identity:q.identity,glareVotes:0)
    q=alteredQ
    let conflict=review(slow,regular)
    precondition(conflict.localStatus == .conflict && !conflict.limitsPoint)
    precondition(conflict.value==q.crossing.value && conflict.endpoint!.observed==q.crossing.value)
    let clear=SpatialReview(state:.regular,repeated:0,longest:0,sparse:false)
    precondition(review(slow,clear).localStatus == .limited)
    let fast=Array(repeating:t.map{sample(pow(10.0,-pow($0/4,1.45)))},count:4)
    precondition(review(fast,regular).localStatus == .limited)
    let exported=MotorReview.fields(checked,quality:q)
    precondition(exported.count==MotorReview.csvNames.count && exported.dropLast(13).last=="concordancia_local" && exported.dropLast(14).suffix(11).allSatisfy{Double($0) != nil})
    precondition(MotorReview.fields(nil,quality:q).suffix(25).allSatisfy{$0.isEmpty})
    print("Proyección, controles de color, pausas locales, signos, identidad y exportación correctos.")
  }
}

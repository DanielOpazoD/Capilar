import Foundation

@main struct OpticalTimingTest {
  static func main() {
    let t=(0...600).map{Double($0)/30}
    let curve=t.map{pow(10.0,-pow($0/6,1.45))}
    let zones=Array(repeating:curve,count:4)
    func rgb(_ signal:[Double], red:Double=0.15, blue:Double=0.55) -> [RGB] {
      signal.map{RGB(r:140+20*red*$0,g:100+20*$0,b:80+20*blue*$0)}
    }
    precondition(!LightCaution.requiresRejection([.fit],control:.variable))
    for limit in [PointLimit.plateau,.repeated,.optical] {
      precondition(LightCaution.requiresRejection([.fit,limit],control:.variable))
      for state:FollowUp.State? in [nil,.incomplete,.unstable,.consistent] {
        precondition(!LightCaution.requiresRejection([.fit,limit],control:state))
      }
    }
    let normal=rgb(curve),flash=rgb(curve,red:0.35,blue:0.90)
    let plain=Array(repeating:normal,count:4)
    for count in 0...4 {
      let input=Array(repeating:flash,count:count)+Array(repeating:normal,count:4-count)
      precondition(GlareReview.votes(t,input,crossing:6)==count)
    }
    precondition(GlareReview.votes(t,[],crossing:6)==nil)
    precondition(GlareReview.votes(t,plain,crossing:.nan)==nil)
    // Once muestras de 23 no desplazan la mediana de la ventana larga.
    // Con 13 cambia solo la mediana larga, y se pierde la doble confirmación.
    var pulse=flash
    for i in t.indices where t[i]>=19.24 && t[i]<19.62 {pulse[i].b+=45}
    precondition(GlareReview.votes(t,Array(repeating:pulse,count:4),crossing:6)==4)
    pulse[589].b+=45
    pulse[590].b+=45
    precondition(GlareReview.votes(t,Array(repeating:pulse,count:4),crossing:6)==0)

    func inspect(_ colors:[[RGB]],_ z:[[Double]]) -> TemporalReview? {
      TemporalReview.inspect(t,z,colors,crossing:6,fit:6,gap:0)
    }
    let clean=inspect(plain,zones)!
    precondition(clean.supported && clean.run==0 && clean.total<0.06)
    precondition(inspect([],zones)==nil)
    var invalid=plain
    invalid[0][180].g = .nan
    precondition(inspect(invalid,zones)==nil)
    precondition(TemporalReview.inspect(t,zones,plain,crossing:4,fit:4,gap:0)==nil)
    precondition(TemporalReview.inspect(Array(t.prefix(400)),zones.map{Array($0.prefix(400))},
      plain.map{Array($0.prefix(400))},crossing:6,fit:6,gap:0)==nil)
    // Igual tiempo total repetido. Pausas breves separadas frente a un
    // único tramo sin información, también lejos del cruce.
    var separated=normal
    for i in stride(from:10,through:140,by:10) {separated[i]=separated[i-1]}
    let brief=Array(repeating:separated,count:4)
    precondition(inspect(brief,zones)!.supported)
    // La última pausa se prolonga después del cruce. Solo cuentan los
    // once intervalos hasta el cuadro 180 inclusive.
    for (start,count) in [(10,14),(160,14),(170,11)] {
      var held=normal
      for i in start..<(start+14) {held[i]=held[start-1]}
      let lost=inspect(Array(repeating:held,count:4),zones)!
      precondition(!lost.supported && abs(lost.run-Double(count)/30)<1e-6)
    }
    let slower=t.map{pow(10.0,-pow($0/7,1.45))}
    var offset=plain
    offset[0]=rgb(slower)
    offset[3]=rgb(slower)
    precondition(!inspect(offset,zones)!.supported)
    var moved=zones
    moved[1]=slower
    precondition(!inspect(plain,moved)!.supported)
    var q=Stability.evaluate(t,zones,startFrame:1.0/30,restDifference:0.01)!
    q.identity=FingerReview(neighbors:1,linked:true,covered:true,displacement:0.04)
    let uneven=SpatialReview(state:.uneven,repeated:0.12,longest:0.04,sparse:false,heldSeconds:14.0/30)
    func review(_ sectors:[[RGB]]?) -> MotorReview {
      MotorReview.evaluate(t,zones,quality:q,control:t.map{_ in 1.0},
        amplitude:15,worst:0.01,gap:0,spatial:uneven,sectorRGB:sectors)!
    }
    precondition(review(brief).limitsPoint)
    q.glareVotes=3
    precondition(q.glareWarning && review(brief).limitsPoint)
    q.glareVotes=2
    precondition(!q.glareWarning)
    let result=review(brief)
    precondition(result.context == .blockAgreement && !result.limitsPoint)
    precondition(result.value==q.crossing.value && result.temporal!.supported)
    precondition(review(nil).limitsPoint && review(offset).limitsPoint)
    let fields=MotorReview.fields(result,quality:q)
    precondition(fields.count==MotorReview.csvNames.count && fields[fields.count-12]=="2" && fields.dropLast(12).suffix(6).allSatisfy{Double($0) != nil})
    q.identity?.allChecked=false
    precondition(review(brief).limitsPoint)
    print("Reflejos, rachas, bloques, control verde, identidad y exportación de 2.1.12 correctos.")
  }
}

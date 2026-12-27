import Foundation

// Intérprete local. No accede a las imágenes, las etiquetas ni la red.
struct ColorEnvelope: Decodable {
  struct Ensemble: Decodable {
    let offset: Double
    let trees: [[[Double]]]

    func score(_ x:[Double]) -> Double? {
      guard offset.isFinite,!trees.isEmpty,trees.count<=256 else {return nil}
      var total=offset
      for tree in trees {
        var i=0
        while true {
          guard tree.indices.contains(i) else {return nil}
          let row=tree[i]
          guard row.count==5,let feature=Int(exactly:row[0]) else {return nil}
          if feature == -1 {
            total+=row[4]
            break
          }
          guard x.indices.contains(feature),row[1].isFinite,
                let next=Int(exactly:row[x[feature]<=row[1] ? 2:3]),next>i else {return nil}
          i=next
        }
      }
      return total.isFinite ? total : nil
    }
  }

  struct Output: Codable {
    let light:Bool
    let score:Double
    let lo,hi:Double?
  }

  let schema,count:Int
  let lower,upper,optics:Ensemble
  let stable,uncertain,threshold:Double

  func predict(_ input:[Double],crossing c:Double,lo:Double,hi:Double,
               state:String) -> Output? {
    guard schema==1,count==43,input.count==count,input.allSatisfy(\.isFinite),
          c>=0.5,c<=10,lo>=0,lo<=c,c<=hi,hi.isFinite,threshold.isFinite,
          ["estable","sin_confirmar","no_alcanzada"].contains(state) else {return nil}
    let step=c*input[1]
    guard step>=1.0/37,step<=1.0/19 else {return nil}
    // Los árboles se ajustaron con entradas de precisión simple.
    let x=input.map {Double(Float($0))}
    guard x.allSatisfy(\.isFinite),let score=optics.score(x) else {return nil}
    let flag=score>threshold
    let onlyLight=Output(light:flag,score:score,lo:nil,hi:nil)
    let k=state=="estable" ? stable:uncertain
    guard state != "no_alcanzada",k.isFinite,k>0,
          let a=lower.score(x),let b=upper.score(x) else {return onlyLight}
    var left=max(0,min(c-step,c*exp(-k*max(0.035,-a))))
    var right=max(c+step,c*exp(k*max(0.035,b)))
    if flag {
      left=min(lo,left)
      right=max(hi,right)
    }
    guard left.isFinite,right.isFinite,left<c,c<right,right<=min(40,2*hi) else {return onlyLight}
    return Output(light:flag,score:score,lo:left,hi:right)
  }

  static let bundled:ColorEnvelope? = {
    guard let url=Bundle.main.url(forResource:"ColorEnvelope",withExtension:"json"),
          let data=try? Data(contentsOf:url) else {return nil}
    return try? JSONDecoder().decode(ColorEnvelope.self,from:data)
  }()
}

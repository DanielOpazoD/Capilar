import Foundation

@main struct SpatialTest {
  static func main() {
    let t=(0...150).map{Double($0)/30}
    let y=t.map{pow(10,-$0/2)}
    func review(_ z:[[Double]],_ other:[[Double]]?=nil)->SpatialReview {
      SpatialReview.evaluate(t,z,peak:0,end:60,amplitude:1,window:0.38){other ?? z}
    }
    let regular=Array(repeating:y,count:4)
    precondition(review(regular).state == .regular && !review(regular).sparse)
    let high=y.map{$0*1.4}, low=y.map{$0*0.6}
    precondition(review([high,low,high,low]).state == .uneven)
    let fast=t.map{0.6*pow(10,-$0/0.65)}
    for x in [[high,fast,high,fast],[fast,fast,high,high],[high,fast,fast,high]] {
      precondition(review(x).state == .extreme)
      precondition(review(x,regular).state == .regular)
    }
    var frozen=regular
    for j in 0..<4 { for i in 40...56 {frozen[j][i]=frozen[j][39]} }
    precondition(review(frozen).sparse && review(frozen).longest>0.50)
    frozen[2]=y
    precondition(!review(frozen).sparse)
    print("Contraste, ritmos, dos manchas, parches y muestras repetidas correctos.")
  }
}

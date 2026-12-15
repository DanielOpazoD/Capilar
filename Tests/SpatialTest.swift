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
    func band(_ start:Int,_ stop:Int,_ level:Double=95) -> [Double] {
      (0...40).map{ (start...stop).contains($0) ? level : 18 }
    }
    let reference=LocalSupport.axis(band(8,32))!
    precondition(LocalSupport.sameAxis(reference,LocalSupport.axis(band(9,33))!))
    precondition(!LocalSupport.sameAxis(reference,LocalSupport.axis(band(10,34))!))
    precondition(LocalSupport.axis(band(8,32,33)) == nil)
    precondition(LocalSupport.axis(band(4,40)) == nil)
    var broken=band(8,32)
    broken[12]=18
    precondition(LocalSupport.axis(broken) == nil)
    broken[12] = .nan
    precondition(LocalSupport.axis(broken) == nil)
    let skin=y.map{ RGB(r:95+2*$0,g:70+24*$0,b:61+12*$0) }
    let glare=y.map{ RGB(r:95+21*$0,g:70+24*$0,b:61+23*$0) }
    let zones=Array(repeating:skin,count:4)
    precondition(LocalSupport.spectrum(zones,t,peak:0,end:60))
    precondition(!LocalSupport.spectrum([skin,skin,glare,skin],t,peak:0,end:60,controlled:true))
    precondition(!LocalSupport.spectrum([skin,skin,skin],t,peak:0,end:60))
    precondition(!LocalSupport.spectrum(zones,t,peak:0,end:145))
    print("Contraste, ritmos, dos manchas, parches y muestras repetidas correctos.")
  }
}

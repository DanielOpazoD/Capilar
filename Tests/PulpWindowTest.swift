import Foundation
@main struct PulpWindowTest {
  static func main() {
    func band(_ value:Double,_ low:Double,_ high:Double)->TimeBand {
      TimeBand(value:value,rawLower:low,rawUpper:high,scale:1)
    }
    func read(_ elapsed:Double,_ b:TimeBand,_ fit:TimeBand?,_ point:Bool=true,_ reliable:Bool=true)->PulpWindow {
      PulpWindow.classify(elapsed:elapsed,band:b,fit:fit,point:point,reliable:reliable)
    }
    let full = band(15,11,19), edge = band(8.3,8,9)
    precondition(read(20,full,full) == .lowerBound(10))
    precondition(read(20,full,full).title == "≥10 s")
    precondition(read(9.9,edge,edge) == .lowerBound(8))
    precondition(read(10,edge,edge) == .ordinary)
    precondition(read(15,band(10,10,10),full) == .lowerBound(10))
    precondition(read(22,band(11,9,12),full) == .unresolved(10))
    precondition(read(22,full,band(11,8,13)) == .unresolved(10))
    precondition(read(22,full,nil) == .unresolved(10))
    precondition(read(22,full,full,false) == .unresolved(10))
    precondition(read(22,full,full,true,false) == .unusable)
    precondition(read(19,band(2,1,4),nil,false) == .ordinary)
    precondition(read(7.9,band(6,3,9),nil,false) == .ordinary)
    precondition(read(3,full,full) == .unusable)
    precondition(read(.nan,full,nil) == .unusable)
    precondition(read(25,band(.infinity,1,2),nil) == .unusable)
    print("Límites de presentación y abstenciones correctos")
  }
}

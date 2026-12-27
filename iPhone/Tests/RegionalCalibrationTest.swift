import Foundation
#if os(iOS)
import XCTest
@testable import Capilar
#endif

enum CalibrationTest {
  typealias C=RegionalCalibration
  typealias P=RegionalPhotometer
  typealias R=RegionalCapture
  static let targets=[87.0,109,125,148,175,196]
  enum Problem:Error { case check(String) }
  static func check(_ ok:Bool,_ detail:String) throws {
    if !ok { throw Problem.check(detail) }
  }
  static func reject(_ detail:String,_ block:() throws -> Void) throws {
    do { try block() }
    catch { return }
    throw Problem.check(detail)
  }
  static func frame(_ us:Int64,_ center:Double,_ witness:[Double],_ pulse:Bool) -> R.Frame {
    let colors=([center]+witness).map { R.Color(r:160,g:$0,b:90,redHigh:0,greenHigh:0,greenLow:0) }
    let settings=R.Settings(exposureSeconds:1/60,iso:84,redGain:1.6,greenGain:1,blueGain:1.5,
                            lens:0.8,exposureLocked:true,focusLocked:true,whiteBalanceLocked:true)
    return R.Frame(us:us,colors:colors,settings:settings,beaconGreen:pulse ? 195:50)
  }

  static func fixture(_ training:Bool,_ plateau:Double=1) throws -> (R.Report,P.Source) {
    let levels=[0.9,0.05,0.5,0.3,1.1,0.4,0.77,0.6,0.88,0.66,0.93,-0.1,0.22,0,1,0.18,0.7,0.2,0.82,0.1]
    let marks=training ? [0.43,1.7,3.3,4.6,6.3,8.7,11.3,13.36]:[0.43,2.2,3.0,5.3,6.7,8.1,10.8,13.36]
    func flash(_ s:Double) -> Bool { marks.contains { s >= $0 && s < $0+0.16 } }
    func progress(_ t:Double) -> Double {
      if t < -1.1 { return 1 }
      if t < 0 { return 0 }
      if training { return levels[min(19,Int(2*t))] }
      return min(plateau,t/8)
    }
    var frames=[R.Frame](), rows=[P.Source.Row]()
    for i in 0..<420 {
      let s=Double(i)/30
      let q=progress(s-2.9)
      let drift=training ? 0.0 : -3.0*min(1,max(0,(s-6)/2))
      frames.append(frame(Int64((s*1e6).rounded()),165-50*q+drift,
                          targets.map { $0+drift },flash(s)))
    }
    for i in 0...3500 {
      let s=Double(i)/250, q=progress(s-2.9)
      rows.append(P.Source.Row(us:Int64(i*4000),counts:50+35000*exp(-0.65*q),
                              beacon:flash(s) ? 1800:380,trigger:s>=2.9))
    }
    let source=P.Source(schema:"capilar-photodiode-280",origin:"synthetic",independent:true,
                        dark:50,countError:2,timingUS:500,rows:rows)
    let report=try R.compare(frames,frames,width:1080,height:1920,bitrate:12_000_000,drops:0)
    return (report,source)
  }

  static func controls() throws {
    for i in 0..<6 {
      var patches=targets.map { $0*1.025-1.4 }
      patches[i]+=15
      let f=frame(0,151*1.025-1.4,patches,false)
      try check(abs(try C.corrected(f,targets)-151)<1e-6,"Testigo atípico")
    }
    try reject("Extrapolación") {
      _=try C.equivalent(1,[C.Knot(code:2,light:0),C.Knot(code:4,light:1)])
    }
    try reject("Tres testigos ocultos") {
      _=try C.corrected(frame(0,132,[104,109,99,148,175,220],false),targets)
    }
    let (training,reference)=try fixture(true)
    let model=try C.fit(training,reference)
    try reject("Autoverificación") { _=try C.verify(model,training,reference) }
    let (test,sensor)=try fixture(false)
    try reject("Curva en lugar de escalera") { _=try C.fit(test,sensor) }
    let result=try C.verify(model,test,sensor)
    guard let lag=result.calibrated?.delay else { throw Problem.check("Sin respuesta") }
    try check(abs(lag.nominalMS)<45 && lag.minimumMS<=0 && lag.maximumMS>=0,"Reloj congelado")
    let (negative,other)=try fixture(false,0.89)
    let control=try C.verify(model,negative,other)
    try check(control.direct.crossing.state=="sustained" && control.calibrated?.crossing.state=="below"
              && control.calibrated?.delay==nil,"Deriva compartida")
    // Escalar únicamente el canal externo mantiene intacta la predicción de cámara.
    var changed=sensor
    for i in changed.rows.indices where i>800 {
      changed.rows[i].counts=50+0.975*(sensor.rows[i].counts-50)
    }
    let altered=try C.verify(model,test,changed)
    try check(altered.calibrated?.crossing.nominalMS==result.calibrated?.crossing.nominalMS &&
              altered.reference.nominalMS != result.reference.nominalMS,"Filtración del objetivo")
  }
}

#if os(iOS)
final class RegionalCalibrationTest:XCTestCase {
  func testCalibration() throws { try CalibrationTest.controls() }
}
#else
@main
struct CalibrationRunner {
  static func run() throws {
    let args=CommandLine.arguments
    if args.count==2 && args[1]=="--pruebas" {
      try CalibrationTest.controls()
      print("Controles 286 correctos")
      return
    }
    guard args.count==6 && args[1]=="--comparar" else { throw RegionalCalibration.Failure.files }
    let decoder=JSONDecoder()
    func read(_ i:Int) throws -> Data { try RegionalReference.read(URL(fileURLWithPath:args[i])) }
    let model=try RegionalCalibration.fit(decoder.decode(RegionalCapture.Report.self,from:read(2)),
                                         decoder.decode(RegionalPhotometer.Source.self,from:read(3)))
    let report=try RegionalCalibration.verify(model,decoder.decode(RegionalCapture.Report.self,from:read(4)),
                                              decoder.decode(RegionalPhotometer.Source.self,from:read(5)))
    let encoder=JSONEncoder()
    encoder.outputFormatting=[.sortedKeys]
    print(String(decoding:try encoder.encode(report),as:UTF8.self))
  }
  static func main() {
    do { try run() }
    catch { print("No se completó la comparación",error.localizedDescription); exit(1) }
  }
}
#endif

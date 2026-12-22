import Foundation
#if os(iOS)
import XCTest
@testable import Capilar
#endif

enum PhotometerTest {
  typealias P=RegionalPhotometer
  typealias R=RegionalCapture
  typealias S=StudyTest

  static func check(_ ok:Bool, _ label:String) throws { try S.check(ok,label) }
  static func reject(_ name:String, _ block:() throws -> P.Summary) throws {
    do { _ = try block() }
    catch { return }
    throw S.ErrorCase.check(name)
  }
  static func fixture(_ limit:Double, _ decodedLag:Double = 0.0) throws -> (R.Report,P.Source) {
    let pulses=[0.42,1.33,2.71,4.26,6.23,7.95,10.1,11.4,13.31]
    func flash(_ s:Double) -> Bool { pulses.contains { $0<=s && s<$0+0.16 } }
    func progress(_ t:Double) -> Double {
      if t < -1.1 { return 1 }
      if t < 0 { return 0 }
      return min(limit,t/5)
    }
    var rows=[P.Source.Row]()
    for i in 0...3500 {
      let s=Double(i)/250
      let light = 30000*exp(-0.5*progress(s-2.9))
      rows.append(P.Source.Row(us:Int64(i*4000),counts:light+10,beacon:flash(s) ? 800:220,trigger:s>=2.9))
    }
    let external=P.Source(schema:"capilar-photodiode-280",origin:"synthetic",independent:true,
                          dark:10,countError:1,timingUS:1000,rows:rows)
    func frames(_ lag:Double) -> [R.Frame] {
      (0..<420).map { i in
        let s=Double(i)/30
        let q=progress(s-2.9-(s>=2.9 ? lag:0))
        let c=R.Color(r:125,g:160*exp(-0.5*q/2.2),b:110,redHigh:0,greenHigh:0,greenLow:0)
        return R.Frame(us:Int64((s*1e6).rounded()),colors:Array(repeating:c,count:7),
                       settings:S.settings,beaconGreen:flash(s) ? 190:40)
      }
    }
    return (try R.compare(frames(0),frames(decodedLag),width:1080,height:1920,bitrate:12_000_000,drops:0),external)
  }

  static func controls() throws {
    let (x,r) = try fixture(1,0.3)
    let out=try P.compare(x,r)
    try check(out.reference.state=="sustained" && out.direct.state=="sustained","Cruce")
    guard let ref=out.reference.nominalMS, let a=out.directDelay, let b=out.decodedDelay
    else { throw S.ErrorCase.check("Falta diferencia") }
    try check(abs(ref-4500)<=5 && abs(a.nominalMS)<40 && a.minimumMS<=0 && a.maximumMS>=0,"Reloj externo")
    try check(abs(b.nominalMS-300)<40 && b.minimumMS<=300 && b.maximumMS>=300,"Retardo de 300 ms")
    for (level,state) in [(0.89,"below"),(0.90,"uncertain"),(0.91,"sustained")] {
      let (pair,source) = try fixture(level)
      let test = try P.compare(pair,source)
      try check(test.reference.state==state && test.direct.state==state,"Borde de 90 %")
      try check((test.directDelay != nil)==(state=="sustained"),"Diferencia sin cruce")
    }
    var broken=r
    broken.independent=false
    try reject("Origen dependiente") { try P.compare(x,broken) }
    broken=r
    broken.origin="display"
    try reject("Patrón de pantalla") { try P.compare(x,broken) }
    broken=r
    broken.rows[790].trigger=false
    try reject("Doble disparo") { try P.compare(x,broken) }
    broken=r
    broken.rows[694].counts=27500
    try reject("Cambio de luz anticipado") { try P.compare(x,broken) }
    broken=r
    broken.rows[575].counts=27500
    try reject("Ancla inestable") { try P.compare(x,broken) }
    broken=r
    broken.rows[800].counts=10
    try reject("Cero tras restar oscuridad") { try P.compare(x,broken) }
    broken=r
    broken.rows.removeSubrange(33...50)
    try reject("Hueco") { try P.compare(x,broken) }
    broken=r
    broken.rows.removeLast(350)
    try reject("Sin observación final") { try P.compare(x,broken) }
    broken=r
    broken.rows.indices.forEach { broken.rows[$0].counts=25000 }
    try reject("Sin escalón") { try P.compare(x,broken) }
    broken=r
    broken.rows.indices.forEach { broken.rows[$0].counts=50000-r.rows[$0].counts }
    try reject("Polaridad errónea") { try P.compare(x,broken) }
    broken=r
    broken.rows.indices.forEach { broken.rows[$0].beacon=25 }
    try reject("Baliza plana") { try P.compare(x,broken) }
    broken=r
    broken.rows.indices.forEach { if (7.0...8.0).contains(Double($0)/250) { broken.rows[$0].counts=29990 } }
    // Retroceso posterior al cruce de 4,5 s + origen de 2,9 s.
    for i in 2250...2390 { broken.rows[i].counts=29990 }
    let recross=try P.compare(x,broken)
    try check(recross.reference.state=="recross" && recross.directDelay==nil,"Retorno sobre el borde")
  }
}
#if os(iOS)
final class RegionalPhotometerTest: XCTestCase {
  func testOpticalDelay() throws { try PhotometerTest.controls() }
}
#else
@main
struct PhotometerRunner {
  static func compare(_ pair:URL, _ source:URL) throws -> Data {
    let decoder=JSONDecoder()
    let x=try decoder.decode(RegionalCapture.Report.self,from:RegionalReference.read(pair))
    let r=try decoder.decode(RegionalPhotometer.Source.self,from:RegionalReference.read(source))
    let encoder=JSONEncoder()
    encoder.outputFormatting=[.sortedKeys]
    return try encoder.encode(RegionalPhotometer.compare(x,r))
  }
  static func run() throws {
    let a=CommandLine.arguments
    if a.count==2 && a[1]=="--pruebas" {
      try PhotometerTest.controls()
      print("Controles 280 correctos")
    } else if a.count==4 && a[1]=="--comparar" {
      let bytes=try compare(URL(fileURLWithPath:a[2]),URL(fileURLWithPath:a[3]))
      print(String(decoding:bytes,as:UTF8.self))
    } else { throw RegionalPhotometer.Failure.source }
  }
  static func main() {
    do { try run() }
    catch { print("No se completó la comparación",error.localizedDescription); exit(1) }
  }
}
#endif

import Foundation

@main struct ReverseTests {
  static func main() throws {
    let engine = try Decision.engine()
    func run(_ name: String, _ mode: ReflectionLevel = .anatomy) throws -> Measurement {
      let url = URL(fileURLWithPath:name)
      return try Decision.run(Reader.read(url),url:url,engine:engine,level:mode)
    }
    let file = "Resources/Una.mp4"
    let m = try run(file)
    guard let a = m.nail, let path = m.path, let shot = m.shot, m.recoveredNail,
      m.lightCheck == "anatomia_retro", let adjusted = m.curveTime else {
      throw Problem("No se recuperó el ejemplo de uña.")
    }
    precondition(abs(m.release-5.638)<0.25 && abs(adjusted-1.383)<0.5)
    precondition(a.times.count == path.boxes.count && a.times == Array(m.t[shot]))
    precondition(a.anchor>m.release && a.centers.count == a.times.count &&
      a.contour(at:a.anchor).count >= 15 && a.contour(at:a.times.first!-0.05).isEmpty &&
      a.contour(at:a.times.last!+0.05).isEmpty)
    precondition(a.agreement >= 0.55 && a.agreement <= 1.0)
    precondition(m.export14().contains(",anatomia_retro,"))
    precondition(Review().row(key:"prueba",simulation:true,model:m,hint:nil).contains(",anatomia_retro,"))
    do { _ = try run(file,.consensus); preconditionFailure("La referencia ya aceptaba el ejemplo") }
    catch is Withdrawal {}
    for i in [90,180,270] {
      let b = try run("build/una-\(i).mov")
      guard let route = b.nail else { throw Problem("Falta la uña tras el giro") }
      precondition(b.recoveredNail && b.release == m.release && b.seconds == m.seconds)
      precondition(route.times.count==a.times.count && route.agreement==a.agreement)
      for (u,v) in zip(a.centers,route.centers) {
        let expected = i == 90 ? CGPoint(x:u.y,y:1-u.x) :
          (i == 180 ? CGPoint(x:1-u.x,y:1-u.y) : CGPoint(x:1-u.y,y:u.x))
        precondition(hypot(v.x-expected.x,v.y-expected.y)<0.0001,"El contorno no siguió al video")
      }
    }
    for path in ["Tests/Fixtures/destello-cromatico.mp4","Tests/Fixtures/salto-una.mp4","Tests/Fixtures/repetida-una.mp4","Tests/Fixtures/destello-una.mp4","Tests/Fixtures/destello-local.mp4",
      "Tests/Fixtures/salto-verde.mp4","Tests/Fixtures/doble.mp4","Tests/Fixtures/incompleto.mp4"] {
      do { _ = try run(path); preconditionFailure("Cifra en control " + path) }
      catch let h as Withdrawal {
        if path.contains("salto-una") {
          precondition(h.nail != nil && h.anatomyNote?.contains("reposo inicial") == true)
        }
        if path.contains("repetida-una") {
          precondition(h.nail != nil && h.anatomyNote?.contains("final de la observación") == true)
        }
        if path.contains("destello-una") || path.contains("destello-cromatico") {
          precondition(h.lightCheck=="anatomia" && h.nail != nil && h.anatomyNote != nil)
        }
        let line = Review().row(key:"neg",simulation:true,model:nil,hint:h)
        let fields = line.split(separator:"\n")[1].split(separator:",",omittingEmptySubsequences:false)
        precondition(fields[13].isEmpty && fields[20].isEmpty)
      } catch is MultipleEvents {} catch is Problem {}
    }
    // Contornos reales de la ejecución, para dibujar la secuencia en el informe.
    let times = [a.anchor,m.release,m.end]
    let frames: [[String:Any]] = times.map { s in
      let box = m.box(at:s)!
      return ["t":s,"outline":a.contour(at:s).map{[$0.x,$0.y]},
        "box":[box.minX,box.minY,box.width,box.height]]
    }
    let obj:[String:Any] = ["frames":frames,"visible":m.seconds,"result":adjusted,"zones":m.zones]
    let data = try JSONSerialization.data(withJSONObject:obj,options:.sortedKeys)
    try data.write(to:URL(fileURLWithPath:"build/illustration.json"))
    print("OK · Uña, tres giros, inicio, consulta del contorno, controles, exportación y veto del destello.")
  }
}

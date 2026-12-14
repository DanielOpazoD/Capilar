import Foundation

@main struct Safety {
  static func main() throws {
    let e = try Engine(
      model: JSONDecoder().decode(
        Forest.self, from: Data(contentsOf: URL(fileURLWithPath: "Resources/forest.json"))))
    let q = try JSONDecoder().decode(
      Forest.self, from: Data(contentsOf: URL(fileURLWithPath: "Resources/quality.json")))
    let url = URL(fileURLWithPath: "Resources/Contacto.mp4")
    let clip = try Reader.read(url)
    let d = try e.detect(clip)
    let m = try d.estimate(quality: q)
    print("Demo central", m.release, m.seconds, m.area.rect.midX, m.area.rect.midY)
    precondition(abs(m.seconds - 2.4) < 0.45 && abs(m.release - 4.33) < 0.22)
    let rows = m.export14().split(separator: "\n")
    precondition(rows.count == m.t.count + 1)
    precondition(
      rows.allSatisfy { $0.split(separator: ",", omittingEmptySubsequences: false).count == 28 })
    let focus = try e.detect(clip, point: CGPoint(x: 0.47, y: 0.48)).estimate(quality: q)
    precondition(abs(focus.seconds - 2.4) < 0.45)
    var v = Review()
    precondition(!v.ready)
    v.visible = 4.3
    v.returned = 4.2
    v.point = CGPoint(x: 0.48, y: 0.5)
    precondition(!v.ready)
    v.returned = 6.7
    precondition(v.ready && abs(v.duration! - 2.4) < 0.01)
    let key = try Review.fingerprint(url)
    let record = v.row(key: key, simulation: true, model: m, hint: nil)
    precondition(!record.contains("mp4") && !record.contains("Contacto") && key.count == 24)
    precondition(record.split(separator: "\n").count == 2)
    v.reason = "ausente"
    precondition(v.ready && v.duration == nil)
    precondition(v.row(key: key, simulation: false, model: nil, hint: nil).contains("rechazo"))
    for file in [
      "Tests/Fixtures/flat.mp4", "Tests/Fixtures/light.mp4", "Tests/Fixtures/short.mp4",
      "Tests/Fixtures/step.mp4",
    ] {
      let c = try Reader.read(URL(fileURLWithPath: file))
      let r = try? e.detect(c).estimate(quality: q)
      precondition(r == nil)
    }
    print("OK. Medición 1.3, zona asistida, lectura ciega, huella, CSV, 4 rechazos")
  }
}

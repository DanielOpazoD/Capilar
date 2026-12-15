import Foundation

@main struct MobileSafety {
  static func main() throws {
    func forest(_ name: String) throws -> Forest {
      let source = URL(fileURLWithPath: "Resources/" + name + ".json")
      return try JSONDecoder().decode(Forest.self, from: Data(contentsOf: source))
    }
    let model = try MotionEngine(
      engine: Engine(model: forest("forest")), quality: forest("quality"),
      locator: forest("footprint"), calibration: forest("temporal"), bareModel: forest("duration"),
      glare: GlareGate.load(URL(fileURLWithPath: "Resources/glare.json")))
    precondition(model.quality.x.count == 44 && model.locator?.x.count == 46)
    func estimate(_ path: String) throws -> Measurement {
      let url = URL(fileURLWithPath: path)
      return try model.estimate(Reader.read(url), url: url)
    }
    func check(_ m: Measurement, moving: Bool) {
      precondition(m.contact && m.seconds > 0 && (m.path != nil) == moving)
      let csv = m.export14().split(separator: "\n")
      precondition(csv.count == m.t.count + 1)
      let body = csv.dropFirst().map { $0.split(separator: ",", omittingEmptySubsequences: false) }
      precondition(body.allSatisfy { $0.count == 28 && $0[0] == "2.1.16" && $0[26] == "estricto" })
      precondition(body.filter { $0[8] == "reaparicion" }.count == 1)
      precondition(body.filter { $0[8] == "T90" }.count == 1)
      precondition(!m.export14().lowercased().contains("nan,"))
      if let onset = m.movementIndex, let interval = m.fromMovement {
        precondition(onset < m.c.start && interval > m.seconds)
        precondition(abs(interval - (m.end - m.t[onset])) < 0.000001)
        precondition(body.filter { $0[8] == "movimiento" }.count == 1)
        precondition(body.allSatisfy { !$0[22].isEmpty && !$0[23].isEmpty })
      } else {
        precondition(body.allSatisfy { $0[22].isEmpty && $0[23].isEmpty })
      }
      if let adjusted = m.calibrated {
        precondition(m.fromMovement != nil && adjusted.isFinite)
        precondition(abs(adjusted - m.fromMovement!) <= min(0.45, 0.22 * m.seconds) + 1e-8)
        precondition(body.allSatisfy { abs((Double($0[24]) ?? -1) - adjusted) < 1e-6 })
      } else {
        precondition(body.allSatisfy { $0[24].isEmpty })
      }
      if let bare = m.bare {
        precondition(body.allSatisfy { abs((Double($0[25]) ?? -1) - bare) < 1e-6 })
        precondition(abs(bare - m.fromMovement!) <= min(0.45, 0.22 * m.seconds) + 1e-8)
      } else {
        precondition(body.allSatisfy { $0[25].isEmpty })
      }
      if moving {
        let included = body.filter { $0[20] == "1" }
        let outside = body.filter { $0[20] == "0" }
        precondition(included.count == m.path!.boxes.count)
        precondition(
          outside.count > 0
            && outside.allSatisfy { $0[12].isEmpty && $0[21].isEmpty && $0[3].isEmpty })
        precondition(included.allSatisfy { $0[19] == "meseta_seguida" && !$0[21].isEmpty })
        precondition(Set(included.map { $0[12] + "/" + $0[13] }).count > 2)
        precondition(m.box(at: 0) == nil && m.box(at: m.release) != nil && m.box(at: m.end) != nil)
      }
    }
    let a = try estimate("Resources/Contacto.mp4")
    check(a, moving: false)
    precondition(abs(a.seconds - 2.4) < 0.25 && abs(a.release - 4.33) < 0.10)
    let b = try estimate("Tests/Fixtures/movil.mp4")
    check(b, moving: true)
    precondition(abs(b.seconds - 1.79526) < 0.50 && abs(b.release - 4.67724) < 0.25)
    let d = try estimate("Tests/Fixtures/giro.mov")
    check(d, moving: true)
    precondition(
      abs(d.seconds - b.seconds) < 1e-8 && abs(d.area.rect.midX - b.area.rect.midY) < 1e-6
        && abs(d.area.rect.midY + b.area.rect.midX - 1) < 1e-6)
    precondition(abs(b.bare! - d.bare!) < 0.005)
    precondition(b.calibrated != nil && d.calibrated != nil)
    precondition(abs(b.calibrated! - d.calibrated!) < 0.005)
    print("OK · reposo, seguimiento, giro, cronología, CSV y trayectorias")
    let file = URL(fileURLWithPath: "Tests/Fixtures/movil.mp4")
    let clip = try Reader.read(file)
    let focus = CGPoint(x: 0.393187, y: 0.364497)
    let assisted = try model.followed(clip, url: file, point: focus, at: 4.67724)
    check(assisted, moving: true)
    precondition((try? model.followed(clip, url: file, point: focus, at: 0.2)) == nil)
    precondition((try? model.followed(clip, url: file, point: focus, at: clip.time.last!)) == nil)
    var v = Review()
    v.visible = 4.67724
    v.returned = 6.6
    v.point = focus
    let key = try Review.fingerprint(file)
    let record = v.row(key: key, simulation: true, model: b, hint: nil)
    precondition(
      record.split(separator: "\n").allSatisfy {
        $0.split(separator: ",", omittingEmptySubsequences: false).count == 21
      })
    precondition(
      v.ready && key.count == 24 && record.contains("meseta_seguida") && !record.contains("movil"))
    for item in [
      "reflejo-blanco", "borde", "doble", "desplazado", "reflejo", "incompleto", "light", "short",
      "flat", "step",
    ] {
      let url = URL(fileURLWithPath: "Tests/Fixtures/" + item + ".mp4")
      let video = try Reader.read(url)
      precondition((try? model.estimate(video, url: url)) == nil, item)
    }
    // Dos grabaciones simuladas casi indistinguibles. El filtro se abstiene en ambas.
    for name in ["destello-local", "retorno-parecido"] {
      let url = URL(fileURLWithPath: "Tests/Fixtures/" + name + ".mp4")
      let clip = try Reader.read(url)
      var previous = model
      previous.glare = nil
      precondition((try? previous.estimate(clip, url: url)) != nil)
      for isStrict in [true, false] {
        var tested = model
        tested.strictMode = isStrict
        do {
          _ = try tested.estimate(clip, url: url)
          preconditionFailure("Se filtró una cifra tras detectar un posible reflejo")
        } catch let w as Withdrawal {
          precondition(w.lightCheck == (isStrict ? "estricto" : "equilibrado"))
          let row = v.row(key: "ejemplo", simulation: true, model: nil, hint: w)
          let fields = row.split(separator: "\n")[1].split(
            separator: ",", omittingEmptySubsequences: false)
          precondition(
            fields[9] == "posible_reflejo" && fields[13].isEmpty && fields[16].isEmpty
              && fields[17].isEmpty && fields[18].isEmpty)
        }
      }
    }
    let f = model.glare!
    precondition(f.score([], strictMode: true) == nil)
    precondition(f.score([Double](repeating: .nan, count: 116), strictMode: false) == nil)
    var alternate = model
    alternate.strictMode = false
    let relaxed = try alternate.estimate(clip, url: file)
    precondition(relaxed.lightCheck == "equilibrado" && abs(relaxed.seconds - b.seconds) < 1e-7)
    print("OK · Veto de reflejos, CSV sin cifra, dos modos y recuperación visual ambigua")
    print("OK · 10 rechazos, lectura ciega, inicio asistido y marcas fuera de intervalo")
  }
}

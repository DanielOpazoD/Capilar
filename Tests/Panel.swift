import SwiftUI

// Prueba aislada de la tarjeta de resultados. No requiere un video del usuario.
@main struct Panel {
  @MainActor static func main() throws {
    precondition(Content.captureHint("No se encontró textura")?.title == "Falta detalle")
    precondition(Content.captureHint("La silueta cambió")?.title == "Cambió la posición")
    precondition(Content.captureHint("El brillo cambió")?.title == "Revisar la luz")
    precondition(Content.captureHint("No hay curvas")?.title == "Zonas en desacuerdo")
    precondition(Content.captureHint("Otra causa") == nil)
    precondition(Consensus.eligible(strict:0.212, general:0.16999))
    precondition(!Consensus.eligible(strict:0.40, general:0.10))
    precondition(!Consensus.eligible(strict:0.35, general:0.17))
    precondition(!Consensus.eligible(strict:.nan, general:0.11))
    precondition(!Consensus.agrees([]))
    var patch = [Double](repeating:0, count:150)
    let indexes = [0,2,4,8,14,25,27,29,33,39]
    for i in indexes { patch[i] = 0.15; patch[i+1] = 0.6 }
    precondition(Consensus.agrees(patch))
    patch[149] = .nan
    precondition(!Consensus.agrees(patch))
    patch[149] = 0
    for i in indexes { patch[i] = 0.20 }
    precondition(!Consensus.agrees(patch))
    for i in indexes { patch[i] = i < 25 ? 0.04 : 0.23 }
    precondition(!Consensus.agrees(patch))
    let path = URL(fileURLWithPath: "Resources/Contacto.mp4")
    let clip = try Reader.read(path)
    let state = Study()
    precondition(state.lightLevel == .pulp)
    state.lightLevel = .maximum
    state.result = try Decision.run(clip, url: path, engine: Decision.engine(),level:.maximum)
    guard let m = state.result, let estimate = m.calibrated else {
      throw Problem("Falta el ajuste de la demostración.")
    }
    precondition(abs(estimate - 2.4) < 0.05)
    precondition(m.bare != nil && abs(m.bare! - 2.4) < 0.45)
    precondition(m.curveTime != nil && m.lightCheck == "maximo")
    precondition(abs(m.curveTime! - m.bare!) <= 0.35+1e-8)
    let reviewCSV=Review().row(key:"demo",simulation:true,model:m,hint:nil)
    precondition(reviewCSV.contains(",maximo,"+String(format:"%.6f",m.curveTime!)))
    let view = Content(s: state).info(clip).frame(height: 390).preferredColorScheme(.light)
    let renderer = ImageRenderer(content: view)
    renderer.scale = 2
    guard let image = renderer.cgImage,
      let data = NSBitmapImageRep(cgImage: image).representation(using: .png, properties: [:])
    else { throw Problem("No se pudo generar la vista.") }
    try data.write(to: URL(fileURLWithPath: "build/panel.png"))
    let glareFile = URL(fileURLWithPath: "Tests/Fixtures/destello-local.mp4")
    let glareClip = try Reader.read(glareFile)
    do {
      _ = try Decision.run(glareClip, url: glareFile, engine: Decision.engine())
      preconditionFailure("Se esperaba abstención por posible reflejo")
    } catch let h as Withdrawal {
      precondition(h.lightCheck == "estricto")
      state.result = nil
      state.hint = h
      state.error = h.localizedDescription
      let rejected = Content(s: state).info(glareClip).frame(height: 390).preferredColorScheme(
        .light)
      let graphic = ImageRenderer(content: rejected)
      graphic.scale = 2
      guard let cg = graphic.cgImage,
        let bytes = NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:])
      else { throw Problem("No se pudo generar el panel de revisión.") }
      try bytes.write(to: URL(fileURLWithPath: "build/rechazo.png"))
    }
    for level in [ReflectionLevel.balanced, .strict, .maximum, .consensus, .anatomy, .spatial] {
      let v = try Decision.run(clip, url: path, engine: Decision.engine(), level: level)
      precondition(v.lightCheck == (level == .anatomy ? "consenso" : level.rawValue) && v.seconds == m.seconds)
      do {
        _ = try Decision.run(glareClip, url: glareFile, engine: Decision.engine(), level: level)
        preconditionFailure("Se esperaba abstención")
      } catch let h as Withdrawal {
        precondition(h.lightCheck == level.rawValue)
      }
    }
    let flashURL = URL(fileURLWithPath: "Tests/Fixtures/salto-verde.mp4")
    let green = try Reader.read(flashURL)
    for mode in [ReflectionLevel.balanced, .strict, .maximum, .consensus, .anatomy, .spatial] {
      do {
        _ = try Decision.run(green, url: flashURL, engine: Decision.engine(), level: mode)
        preconditionFailure("Un salto global generó una cifra.")
      } catch let w as Withdrawal {
        precondition(w.lightCheck == mode.rawValue && w.localizedDescription.contains("fondo"))
      }
    }
    let spatial = try SpatialFilter(Decision.resource("spatial"))
    let zeros = [Double](repeating: 0.0, count: 116)
    var v = [Double](repeating: 0.0, count: 150)
    precondition(spatial.vote(zeros, [], previous: 0.1) == nil)
    v[27] = .nan
    precondition(spatial.vote(zeros,v,previous:0.01)==nil)
    v[27] = 0
    precondition(spatial.vote(zeros,v,previous:.infinity)==nil)
    func test(_ red: Double, _ previous: Double, _ score: Double, _ stable: Bool = true) -> Bool {
      SpatialFilter.Vote(stable: stable, combined: score, red: red, previous: previous).accepted
    }
    precondition(!test(0.22,0.212,0.18) && !test(0.20,0.30,0.26))
    precondition(test(0.2199,0.212,0.2599) && test(0.43,0.211,0.45))
    precondition(!test(0.05,0.1,0.12,false))
    for filename in ["Tests/Fixtures/movil.mp4","Tests/Fixtures/giro.mov"] {
      let file=URL(fileURLWithPath: filename)
      let video=try Reader.read(file)
      let s=try Decision.run(video,url:file,engine:Decision.engine(),level:.spatial)
      precondition(s.lightCheck=="espacial" && s.bare != nil)
    }
    state.lightLevel = .anatomy
    let sample = URL(fileURLWithPath: "Resources/Una.mp4")
    let raw = try Reader.read(sample)
    let reverse = try Decision.run(raw,url:sample,engine:Decision.engine(),level:.anatomy)
    precondition(reverse.recoveredNail && reverse.nail != nil)
    state.hint = nil
    state.result = reverse
    state.error = nil
    state.position = reverse.release
    let card = Content(s: state).info(raw).frame(height: 418).preferredColorScheme(.light)
    let snapshot = ImageRenderer(content:card)
    snapshot.scale = 2
    guard let cg = snapshot.cgImage,
      let bytes = NSBitmapImageRep(cgImage:cg).representation(using:.png,properties:[:])
      else { throw Problem("No se generó el panel de Anatomía.") }
    try bytes.write(to:URL(fileURLWithPath:"build/anatomia-panel.png"))
    let home = Content(s: state).home.frame(width: 865, height: 590).preferredColorScheme(.light)
    let host = NSHostingView(rootView:home)
    host.frame=CGRect(x:0,y:0,width:865,height:590)
    host.appearance = NSAppearance(named:.aqua)
    let window = NSWindow(contentRect:host.frame,styleMask:[.borderless],backing:.buffered,defer:false)
    window.contentView=host
    host.layoutSubtreeIfNeeded()
    if let bitmap=host.bitmapImageRepForCachingDisplay(in:host.bounds) {
      host.cacheDisplay(in:host.bounds,to:bitmap)
      if let data=bitmap.representation(using:.png,properties:[:]) {
        try data.write(to:URL(fileURLWithPath:"build/native-home.png"))
      }
    }
    print("OK · integridad espacial, límites, giro y rechazo de datos incompletos")
    print("OK · niveles de reflejos y trazabilidad")
    print("OK · T90", m.seconds, "movimiento", m.fromMovement!, "ajuste", estimate)
  }
}

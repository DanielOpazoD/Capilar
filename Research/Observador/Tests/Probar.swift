import SwiftUI
import AVFoundation

@main struct Pruebas {
    static func errorEsperado<T>(_ f: () throws -> T) {
        do { _ = try f(); fatalError("Faltó detectar un error") } catch {}
    }

    @MainActor static func esperar(_ segundos: Double) {
        RunLoop.main.run(until: Date().addingTimeInterval(segundos))
    }

    @MainActor static func main() throws {
        _ = NSApplication.shared
        NSApp.setActivationPolicy(.accessory)
        let root = URL(fileURLWithPath: CommandLine.arguments[1]).standardizedFileURL
        let fm = FileManager.default
        let dir = fm.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try fm.createDirectory(at: dir, withIntermediateDirectories: true)
        defer { try? fm.removeItem(at: dir) }
        let out = URL(fileURLWithPath: CommandLine.arguments[2])
        try fm.createDirectory(at: out, withIntermediateDirectories: true)
        let orig = try JSONDecoder().decode(Programa.self, from: Data(contentsOf: root.appendingPathComponent("programa.json")))
        let orden = try orig.secuencia()
        // Cambian la identidad, la clave y los tiempos. No se escribe en el registro del participante.
        var claves = [String: Clave]()
        for (i, k) in orig.hashes.keys.sorted().enumerated() {
            let t = i % 10 == 0 ? nil : 2.0
            let x = i % 4 == 0 ? nil : 2.25
            claves[k] = Clave(truth: t, hz: 25, glove: i%2 == 0, scene: "prueba", onset: 1,
                              seconds: x, point: x == nil ? nil : i%3 != 0,
                              lo: x == nil ? nil : 1.75, hi: x == nil ? nil : 2.5)
        }
        let tmp = try JSONEncoder().encode(claves)
        let p = Programa(pilot: "0000000000000000", blocks: orig.blocks, hashes: orig.hashes,
                         commit: "prueba", plan: "prueba", answers: huella(tmp))
        let pg = try JSONEncoder().encode(p)
        try pg.write(to: dir.appendingPathComponent("programa.json"))
        let fake = try Sello.sellar(tmp)
        try fake.write(to: dir.appendingPathComponent("banco.bin"))
        try fm.createSymbolicLink(at: dir.appendingPathComponent("clips"), withDestinationURL: root.appendingPathComponent("clips"))
        func cargar() throws -> Sesion { try Sesion(recursos: dir, base: dir) }
        let s = try cargar()
        precondition(s.indice == 0 && !s.reloj && s.pantalla == .bienvenida)
        errorEsperado { try Sello.abrir(fake, programa: p, historial: s.registro, ensayos: orden) }
        let v = NSHostingView(rootView: Interfaz(s: s))
        let w = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 970, height: 670), styleMask: [.titled],
                         backing: .buffered, defer: false)
        w.contentView = v
        w.setContentSize(.init(width: 970, height: 670))
        func capas(_ layer: CALayer) -> [AVPlayerLayer] {
            if let p = layer as? AVPlayerLayer { return [p] }
            return (layer.sublayers ?? []).flatMap { capas($0) }
        }
        func verificarImagen(_ v: NSView) {
            for _ in 0..<30 {
                let visibles = capas(v.layer!).filter { $0.isReadyForDisplay && $0.player?.timeControlStatus == .playing }
                if let l = visibles.first, l.videoRect.width > 180 && l.videoRect.height > 320 && l.player?.rate == 1 {
                    print("OK · AVPlayerLayer a velocidad real con imagen de", l.videoRect.size)
                    return
                }
                esperar(0.05)
            }
            let ls = capas(v.layer!)
            for l in ls { print("capa", l.videoRect.size, l.isReadyForDisplay, l.bounds) }
            preconditionFailure("Falta imagen de vídeo a velocidad real")
        }
        func captura(_ name: String) throws {
            esperar(0.15)
            v.layoutSubtreeIfNeeded()
            let rep = v.bitmapImageRepForCachingDisplay(in: v.bounds)!
            v.cacheDisplay(in: v.bounds, to: rep)
            try rep.representation(using: .png, properties: [:])!.write(to: out.appendingPathComponent(name+".png"))
        }
        func reproducir(_ sesion: Sesion) {
            sesion.preparar()
            sesion.reproducir()
            for _ in 0..<80 {
                if sesion.player.timeControlStatus == .playing && sesion.player.currentTime().seconds > 0.1 { break }
                esperar(0.05)
            }
            precondition(sesion.pantalla == .reproduciendo && sesion.player.timeControlStatus == .playing)
        }
        func espacio(autorepeticion: Bool = false) {
            let e = NSEvent.keyEvent(with: .keyDown, location: .zero, modifierFlags: [],
                                     timestamp: ProcessInfo.processInfo.systemUptime,
                                     windowNumber: w.windowNumber, context: nil, characters: " ",
                                     charactersIgnoringModifiers: " ", isARepeat: autorepeticion, keyCode: 49)!
            NSApp.sendEvent(e)
        }
        s.iniciar()
        try captura("inicio")
        s.preparar()
        try captura("listo")
        reproducir(s)
        s.interrumpir("prueba")
        let vuelta = try cargar()
        precondition(vuelta.pendiente && vuelta.indice == 0)
        reproducir(s)
        verificarImagen(v)
        try captura("mental")
        espacio()
        precondition(s.pantalla == .responder && s.tiempo == nil)
        s.responder(.tiempo)
        precondition(s.indice == 0)
        try captura("respuesta")
        let reanudado = try cargar()
        precondition(reanudado.pantalla == .responder && reanudado.registro.actual.pases == 2)
        s.texto = "2,75"
        s.responder(.tiempo)
        precondition(s.indice == 1 && s.registro.respuestas[0].valor == 2.75)
        precondition(leerTiempo(" 1.25 ") == 1.25 && leerTiempo("0") == nil && leerTiempo("NaN") == nil)
        precondition(leerTiempo("-1") == nil && leerTiempo("1,2,3") == nil && leerTiempo("1e2") == nil)
        var r = s.registro
        func anexar(_ e: Ensayo, omitir: Bool = false) {
            let toma = Intento(pases: 1, inicio: Marca(reloj: 1, video: 1), fin: Marca(reloj: 3, video: 3), detenido: true)
            r.respuestas.append(Respuesta(id: e.id, metodo: e.metodo, decision: omitir ? .noEvaluable : .tiempo,
                                          valor: omitir ? nil : 2, toma: toma, fecha: Date()))
        }
        for e in orden[1...11] { anexar(e) }
        try s.almacen.guardar(r)
        let reloj = try cargar()
        precondition(reloj.reloj && reloj.actual!.bloque.practica)
        reloj.iniciar()
        let v2 = NSHostingView(rootView: Interfaz(s: reloj))
        w.contentView = v2
        w.setContentSize(.init(width: 970, height: 670))
        reproducir(reloj)
        verificarImagen(v2)
        espacio()
        precondition(reloj.marcado)
        esperar(0.3)
        espacio(autorepeticion: true)
        precondition(reloj.pantalla == .reproduciendo)
        v2.layoutSubtreeIfNeeded()
        let im = v2.bitmapImageRepForCachingDisplay(in: v2.bounds)!
        v2.cacheDisplay(in: v2.bounds, to: im)
        try im.representation(using: .png, properties: [:])!.write(to: out.appendingPathComponent("reloj.png"))
        espacio()
        precondition(reloj.pantalla == .responder && reloj.tiempo! >= 0.29 && reloj.tiempo! < 3)
        reloj.responder(.tiempo)
        let trasReloj = try cargar()
        precondition(trasReloj.indice == 13 && trasReloj.registro.respuestas.last?.valor != nil)
        reproducir(trasReloj)
        let total = trasReloj.player.currentItem!.duration.seconds
        precondition(total > 1)
        trasReloj.player.seek(to: CMTime(seconds: total - 0.35, preferredTimescale: 600), toleranceBefore: .zero, toleranceAfter: .zero)
        for _ in 0..<50 {
            if trasReloj.pantalla == .responder { break }
            esperar(0.05)
        }
        precondition(trasReloj.pantalla == .responder && trasReloj.tiempo == nil)
        trasReloj.responder(.sinCambio)
        precondition(trasReloj.registro.respuestas.last?.decision == .sinCambio)
        r = trasReloj.registro
        for e in orden[14..<223] { anexar(e) }
        precondition(!fm.fileExists(atPath: s.almacen.carpeta.appendingPathComponent("Informe.txt").path))
        errorEsperado { try Sello.abrir(fake, programa: p, historial: r, ensayos: orden) }
        anexar(orden[223], omitir: true)
        errorEsperado { try Sello.abrir(fake.dropLast(), programa: p, historial: r, ensayos: orden) }
        try s.almacen.guardar(r)
        let listo = try cargar()
        precondition(listo.pantalla == .completado && listo.informe.contains("Señal a favor del observador"))
        let csv = try String(contentsOf: s.almacen.carpeta.appendingPathComponent("Lecturas.csv"), encoding: .utf8)
        precondition(csv.split(separator: "\n").count == 221 && !csv.contains("2.750000"))
        let ejemplo = Par(a: 2, b: 1.5, referencia: 1, guante: false)
        precondition(remuestreo(Array(repeating: ejemplo, count: 19)) == nil)
        precondition(remuestreo(Array(repeating: ejemplo, count: 20)) == 0.5...0.5)
        let vacio = Clave(truth: nil, hz: 20, glove: false, scene: "sin", onset: 1,
                          seconds: nil, point: nil, lo: nil, hi: nil)
        let sinPares = try Informe(ensayos: orden, registro: r, claves: claves.mapValues { _ in vacio })
        precondition(sinPares.texto.contains("sin pares con cifra") && !sinPares.texto.contains("Señal a favor"))
        print("OK · ensayos temporales, teclado, interrupción, recuperación, enmascaramiento y cierre")
    }
}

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
            let t: Double? = i % 10 == 0 ? nil : i < 25 ? 8.5 : 2.0
            let x = i % 4 == 0 ? nil : (t ?? 2) + 0.25
            claves[k] = Clave(truth: t, hz: 25, glove: i%2 == 0, scene: "prueba", onset: 1,
                              seconds: x, point: x == nil ? nil : i%3 != 0,
                              lo: x == nil ? nil : 1.75, hi: x == nil ? nil : 2.5)
        }
        let tmp = try JSONEncoder().encode(claves)
        let p = Programa(version: 2, pilot: "0000000000000000", blocks: orig.blocks, hashes: orig.hashes,
                         commit: "prueba", plan: "prueba", answers: huella(tmp))
        let pg = try JSONEncoder().encode(p)
        try pg.write(to: dir.appendingPathComponent("programa.json"))
        let fake = try Sello.sellar(tmp)
        try fake.write(to: dir.appendingPathComponent("banco.bin"))
        try fm.createSymbolicLink(at: dir.appendingPathComponent("clips"), withDestinationURL: root.appendingPathComponent("clips"))
        func cargar() throws -> Sesion { try Sesion(recursos: dir, base: dir) }
        let s = try cargar()
        precondition(s.indice == 0 && s.pantalla == .bienvenida)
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
        func tecla(_ code: UInt16, _ char: String) {
            let e = NSEvent.keyEvent(with: .keyDown, location: .zero, modifierFlags: [],
                                     timestamp: ProcessInfo.processInfo.systemUptime,
                                     windowNumber: w.windowNumber, context: nil, characters: char,
                                     charactersIgnoringModifiers: char, isARepeat: false, keyCode: code)!
            w.sendEvent(e)
            esperar(0.05)
        }
        func esperarVideo(_ sesion: Sesion) {
            for _ in 0..<80 {
                if sesion.player.timeControlStatus == .playing && sesion.player.currentTime().seconds > 0.1 { break }
                esperar(0.05)
            }
            precondition(sesion.pantalla == .reproduciendo && sesion.player.timeControlStatus == .playing)
        }
        s.iniciar()
        try captura("inicio")
        s.reproducir()
        esperarVideo(s)
        s.interrumpir("prueba")
        let vuelta = try cargar()
        precondition(vuelta.pendiente && vuelta.indice == 0)
        s.reproducir()
        esperarVideo(s)
        verificarImagen(v)
        try captura("mental")
        tecla(49," ")
        precondition(s.pantalla == .reproduciendo && s.indice == 0 && s.tiempo == nil)
        s.texto = ""
        s.enviar()
        precondition(s.indice == 0)
        tecla(19,"2")
        tecla(43,",")
        tecla(26,"7")
        tecla(23,"5")
        precondition(s.tiempo == 2.75)
        s.omitir()
        precondition(s.indice == 0)
        try captura("entrada")
        tecla(36,"\r")
        precondition(s.indice == 1 && s.registro.respuestas[0].valor == 2.75)
        esperarVideo(s)
        verificarImagen(v)
        tecla(36,"\r")
        precondition(s.indice == 1 && s.texto == "")
        precondition(leerTiempo(" 1.25 ") == 1.25 && leerTiempo("0") == nil && leerTiempo("NaN") == nil)
        precondition(leerTiempo("-1") == nil && leerTiempo("1,2,3") == nil && leerTiempo("1e2") == nil)
        let total = s.player.currentItem!.duration.seconds
        precondition(total > 1)
        s.player.seek(to: CMTime(seconds: total - 0.35, preferredTimescale: 600), toleranceBefore: .zero, toleranceAfter: .zero)
        for _ in 0..<50 {
            if s.pantalla == .responder { break }
            esperar(0.05)
        }
        precondition(s.pantalla == .responder && s.tiempo == nil)
        try captura("respuesta")
        let reanudado = try cargar()
        precondition(reanudado.pantalla == .responder && reanudado.registro.actual.pases == 1)
        tecla(18,"1")
        tecla(47,".")
        tecla(19,"2")
        tecla(23,"5")
        precondition(s.tiempo == 1.25)
        tecla(36,"\r")
        precondition(s.indice == 2 && s.registro.respuestas.last?.valor == 1.25)
        esperarVideo(s)
        s.omitir()
        precondition(s.indice == 3 && s.registro.respuestas.last?.valor == nil)
        for _ in 3..<10 {
            esperarVideo(s)
            s.texto = "2"
            s.enviar()
        }
        precondition(s.indice == 10 && s.pantalla == .bienvenida && s.player.currentItem == nil)
        let guardado = try cargar()
        precondition(guardado.indice == 10 && guardado.actual?.bloque.block == 2)
        let raw = try String(contentsOf: guardado.almacen.ruta, encoding: .utf8)
        for key in ["inicio","fin","fecha","instante","reloj","video","pulsacion"] {
            precondition(!raw.contains("\""+key+"\""))
        }
        var r = guardado.registro
        func anexar(_ e: Ensayo, omitir: Bool = false) {
            r.respuestas.append(Respuesta(id: e.id, valor: omitir ? nil : claves[e.id]?.truth, pases: 1))
        }
        for e in orden[10..<109] { anexar(e) }
        precondition(!fm.fileExists(atPath: guardado.almacen.carpeta.appendingPathComponent("Informe.txt").path))
        errorEsperado { try Sello.abrir(fake, programa: p, historial: r, ensayos: orden) }
        anexar(orden[109], omitir: true)
        errorEsperado { try Sello.abrir(fake.dropLast(), programa: p, historial: r, ensayos: orden) }
        try guardado.almacen.guardar(r)
        let listo = try cargar()
        precondition(listo.pantalla == .completado && listo.informe.contains("Desde 8 s"))
        precondition(!listo.informe.contains("Cronómetro"))
        let csv = try String(contentsOf: guardado.almacen.carpeta.appendingPathComponent("Lecturas.csv"), encoding: .utf8)
        let lines = csv.split(separator: "\n")
        precondition(lines.count == 111 && csv.contains("2.750000") && csv.contains("omitido"))
        precondition(!csv.contains("inicio_video_s") && !csv.contains("fin_video_s"))
        let ejemplo = Par(a: 2, b: 1.5, referencia: 1, guante: false)
        precondition(remuestreo(Array(repeating: ejemplo, count: 19)) == nil)
        precondition(remuestreo(Array(repeating: ejemplo, count: 20)) == 0.5...0.5)
        let vacio = Clave(truth: nil, hz: 20, glove: false, scene: "sin", onset: 1,
                          seconds: nil, point: nil, lo: nil, hi: nil)
        let sinPares = try Informe(ensayos: orden, registro: r, claves: claves.mapValues { _ in vacio })
        precondition(sinPares.texto.contains("sin pares con cifra") && !sinPares.texto.contains("Señal a favor"))
        print("OK · entrada durante y después del vídeo, teclado, avance, omisión, pausa, reanudación y cierre")
    }
}

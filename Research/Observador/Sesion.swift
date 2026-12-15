import SwiftUI
import AVFoundation
import Combine

@MainActor final class Sesion: ObservableObject {
    enum Pantalla { case bienvenida, listo, reproduciendo, responder, completado, fallo }
    @Published private(set) var pantalla: Pantalla = .bienvenida
    @Published private(set) var registro: Registro
    @Published var texto = ""
    @Published private(set) var aviso = ""
    @Published private(set) var informe = ""
    let programa: Programa
    let orden: [Ensayo]
    let almacen: Almacen
    let recursos: URL
    let player = AVPlayer()
    private var monitor: Any?
    private var subs = Set<AnyCancellable>()
    private var fin, fallo, atasco, estado: AnyCancellable?
    private var prepared = false
    private var previousOptions: NSApplication.PresentationOptions?

    var indice: Int { registro.respuestas.count }
    var actual: Ensayo? { indice < orden.count ? orden[indice] : nil }
    var totalHechos: Int { orden.prefix(indice).filter { !$0.bloque.practica }.count }
    var reloj: Bool { actual?.metodo == .reloj }
    var marcado: Bool { registro.actual.inicio != nil }
    var tiempo: Double? { reloj ? registro.actual.segundos : leerTiempo(texto) }
    var sesionNueva: Bool {
        guard let e = actual else { return false }
        return e.bloque.session == 2 && e.bloque.block == 1 && e.posicion == 0
    }
    var pendiente: Bool { registro.actual.pases > 0 && !registro.actual.detenido }

    init(recursos: URL, base: URL) throws {
        self.recursos = recursos
        let bytes = try Data(contentsOf: recursos.appendingPathComponent("programa.json"))
        let p = try JSONDecoder().decode(Programa.self, from: bytes)
        programa = p
        let ensayos = try p.secuencia()
        orden = ensayos
        let folder = try Almacen(base: base, id: p.pilot)
        almacen = folder
        registro = try folder.leer(huella(bytes), ensayos)
        player.isMuted = true
        player.actionAtItemEnd = .pause
        if indice == orden.count { try cerrarPiloto() }
        else if registro.actual.detenido { pantalla = .responder }
    }

    func iniciar() {
        guard !prepared else { return }
        prepared = true
        monitor = NSEvent.addLocalMonitorForEvents(matching: .keyDown) { [weak self] e in
            guard let self, e.keyCode == 49, self.pantalla == .reproduciendo,
                  e.modifierFlags.intersection([.command,.option,.control]).isEmpty else { return e }
            if !e.isARepeat { self.marcar(instante: e.timestamp) }
            return nil
        }
        for name in [NSApplication.didResignActiveNotification, NSWindow.didMiniaturizeNotification] {
            NotificationCenter.default.publisher(for: name).sink { [weak self] _ in
                self?.interrumpir("La ventana dejó de estar activa. Repite este vídeo cuando estés listo.")
            }.store(in: &subs)
        }
    }

    func preparar() {
        guard pantalla == .bienvenida else { return }
        pantalla = .listo
    }

    func reproducir() {
        guard pantalla == .listo, let e = actual else { return }
        do {
            let url = recursos.appendingPathComponent("clips/\(e.id).mp4")
            guard huella(try Data(contentsOf: url)) == programa.hashes[e.id] else {
                throw Problema("El vídeo cambió. Se conserva tu avance.")
            }
            var siguiente = registro
            siguiente.actual = Intento(pases: registro.actual.pases + 1)
            try actualizar(siguiente)
            aviso = ""
            let item = AVPlayerItem(url: url)
            player.replaceCurrentItem(with: item)
            let center = NotificationCenter.default
            fin = center.publisher(for: AVPlayerItem.didPlayToEndTimeNotification, object: item)
                .receive(on: RunLoop.main).sink { [weak self] _ in self?.terminarVideo() }
            fallo = center.publisher(for: AVPlayerItem.failedToPlayToEndTimeNotification, object: item)
                .receive(on: RunLoop.main).sink { [weak self] _ in self?.interrumpir("Se interrumpió la lectura del archivo.") }
            atasco = center.publisher(for: AVPlayerItem.playbackStalledNotification, object: item)
                .receive(on: RunLoop.main).sink { [weak self] _ in self?.interrumpir("Hubo una pausa inesperada. Repite este vídeo.") }
            estado = item.publisher(for: \.status).receive(on: RunLoop.main).sink { [weak self] status in
                if status == .failed { self?.interrumpir("No se pudo reproducir el vídeo.") }
            }
            previousOptions = NSApp.presentationOptions
            if !NSApp.presentationOptions.contains(.fullScreen) {
                NSApp.presentationOptions = [.autoHideMenuBar, .autoHideDock]
            }
            pantalla = .reproduciendo
            player.play()
        } catch { mostrarFallo(error) }
    }

    private func parar() {
        fin = nil
        fallo = nil
        atasco = nil
        estado = nil
        player.pause()
        player.replaceCurrentItem(with: nil)
        if let options = previousOptions, !options.contains(.fullScreen) {
            NSApp.presentationOptions = options
        }
        previousOptions = nil
    }

    func interrumpir(_ razon: String) {
        guard pantalla == .reproduciendo else { return }
        parar()
        aviso = razon
        pantalla = .listo
    }

    func marcar(instante: TimeInterval = ProcessInfo.processInfo.systemUptime) {
        guard pantalla == .reproduciendo, player.timeControlStatus == .playing else { return }
        let t = player.currentTime().seconds
        guard t.isFinite, t > 0 else { return }
        let marca = Marca(reloj: instante, video: t)
        if reloj && !marcado {
            registro.actual.inicio = marca
        } else {
            registro.actual.fin = marca
            terminarVideo()
        }
    }

    func terminarVideo() {
        guard pantalla == .reproduciendo else { return }
        parar()
        var siguiente = registro
        siguiente.actual.detenido = true
        do {
            try actualizar(siguiente)
            pantalla = .responder
        } catch { mostrarFallo(error) }
    }

    func responder(_ decision: DecisionHumana) {
        guard pantalla == .responder, let e = actual else { return }
        let valor = decision == .tiempo ? tiempo : nil
        guard decision != .tiempo || valor != nil else { return }
        var siguiente = registro
        siguiente.respuestas.append(Respuesta(id: e.id, metodo: e.metodo, decision: decision,
            valor: valor, toma: registro.actual, fecha: Date()))
        siguiente.actual = Intento()
        do {
            try actualizar(siguiente)
            texto = ""
            aviso = ""
            if let proximo = actual { pantalla = proximo.posicion == 0 ? .bienvenida : .listo }
            else { try cerrarPiloto() }
        } catch { mostrarFallo(error) }
    }

    private func actualizar(_ r: Registro) throws {
        try almacen.guardar(r)
        registro = r
    }

    private func cerrarPiloto() throws {
        let bytes = try Data(contentsOf: recursos.appendingPathComponent("banco.bin"))
        let claves = try Sello.abrir(bytes, programa: programa, historial: registro, ensayos: orden)
        let resultado = try Informe(ensayos: orden, registro: registro, claves: claves)
        try almacen.escribir(Data(resultado.csv.utf8), en: almacen.carpeta.appendingPathComponent("Lecturas.csv"))
        try almacen.escribir(Data(resultado.texto.utf8), en: almacen.carpeta.appendingPathComponent("Informe.txt"))
        informe = resultado.texto
        pantalla = .completado
    }

    private func mostrarFallo(_ error: Error) {
        parar()
        aviso = error.localizedDescription
        pantalla = .fallo
    }
}

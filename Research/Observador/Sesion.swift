import SwiftUI
import AVFoundation
import Combine

@MainActor final class Sesion: ObservableObject {
    enum Pantalla { case bienvenida, reproduciendo, responder, completado, fallo }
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
    private var subs = Set<AnyCancellable>()
    private var fin, fallo, atasco, estado: AnyCancellable?
    private var prepared = false
    private var previousOptions: NSApplication.PresentationOptions?

    var indice: Int { registro.respuestas.count }
    var actual: Ensayo? { indice < orden.count ? orden[indice] : nil }
    var tiempo: Double? { leerTiempo(texto) }
    var pendiente: Bool { registro.actual.pases > 0 && !registro.actual.vistoCompleto }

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
        else if registro.actual.vistoCompleto { pantalla = .responder }
    }

    func iniciar() {
        guard !prepared else { return }
        prepared = true
        for name in [NSApplication.didResignActiveNotification, NSWindow.didMiniaturizeNotification] {
            NotificationCenter.default.publisher(for: name).sink { [weak self] _ in
                self?.interrumpir("La ventana dejó de estar activa. Repite este vídeo cuando estés listo.")
            }.store(in: &subs)
        }
    }

    func reproducir() {
        guard pantalla == .bienvenida, let e = actual else { return }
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
            if previousOptions == nil { previousOptions = NSApp.presentationOptions }
            if !NSApp.presentationOptions.contains(.fullScreen) {
                NSApp.presentationOptions = [.autoHideMenuBar, .autoHideDock]
            }
            pantalla = .reproduciendo
            player.play()
        } catch { mostrarFallo(error) }
    }

    private func parar(restaurar: Bool = true) {
        fin = nil
        fallo = nil
        atasco = nil
        estado = nil
        player.pause()
        player.replaceCurrentItem(with: nil)
        guard restaurar else { return }
        if let options = previousOptions, !options.contains(.fullScreen) {
            NSApp.presentationOptions = options
        }
        previousOptions = nil
    }

    func interrumpir(_ razon: String) {
        guard pantalla == .reproduciendo else { return }
        parar()
        texto = ""
        aviso = razon
        pantalla = .bienvenida
    }

    // El final natural del archivo solo define la pantalla que se restaura al volver.
    func terminarVideo() {
        guard pantalla == .reproduciendo else { return }
        parar(restaurar: false)
        var siguiente = registro
        siguiente.actual.vistoCompleto = true
        do {
            try actualizar(siguiente)
            pantalla = .responder
        } catch { mostrarFallo(error) }
    }

    func enviar() {
        guard let valor = tiempo else { return }
        confirmar(valor)
    }

    func omitir() {
        guard texto.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { return }
        confirmar(nil)
    }

    private func confirmar(_ valor: Double?) {
        guard pantalla == .responder || (pantalla == .reproduciendo && player.timeControlStatus == .playing),
              let e = actual, registro.actual.pases > 0 else { return }
        var siguiente = registro
        siguiente.respuestas.append(Respuesta(id: e.id, valor: valor, pases: registro.actual.pases))
        siguiente.actual = Intento()
        let avanzar = e.posicion+1 < e.bloque.clips.count
        do {
            try actualizar(siguiente)
            parar(restaurar: !avanzar)
            texto = ""
            aviso = ""
            if actual == nil {
                try cerrarPiloto()
            } else {
                pantalla = .bienvenida
                if avanzar { reproducir() }
            }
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

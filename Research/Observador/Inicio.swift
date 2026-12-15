import SwiftUI

final class Delegado: NSObject, NSApplicationDelegate {
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
    func applicationDidFinishLaunching(_ notification: Notification) {
        NSApplication.shared.activate(ignoringOtherApps: true)
    }
}

@main struct Observador: App {
    @NSApplicationDelegateAdaptor(Delegado.self) var delegate
    private let sesion: Result<Sesion, Error>
    init() {
        sesion = Result {
            guard let dir = Bundle.main.resourceURL else { throw Problema("Faltan los vídeos del banco.") }
            let base = try FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask,
                                                   appropriateFor: nil, create: true)
            return try Sesion(recursos: dir, base: base.appendingPathComponent("Capilar Observador"))
        }
    }
    var body: some Scene {
        Window("Capilar · Observador", id: "observador") {
            switch sesion {
            case .success(let s): Interfaz(s: s)
            case .failure(let e): avisoError(e.localizedDescription)
            }
        }.defaultSize(width: 970, height: 670).windowResizability(.contentMinSize)
    }
}

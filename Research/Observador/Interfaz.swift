import SwiftUI
import AVFoundation

private let tinta = Color(red: 0.065, green: 0.16, blue: 0.20)
private let gris = Color(red: 0.29, green: 0.38, blue: 0.42)
private let verde = Color(red: 0.00, green: 0.40, blue: 0.37)
private let agua = Color(red: 0.86, green: 0.95, blue: 0.93)
private let papel = Color(red: 0.97, green: 0.98, blue: 0.975)

private struct Primario: ButtonStyle {
    @Environment(\.isEnabled) var enabled
    func makeBody(configuration: Configuration) -> some View {
        configuration.label.font(.system(size: 16, weight: .semibold))
            .frame(maxWidth: .infinity, minHeight: 48)
            .foregroundStyle(.white)
            .background(verde.opacity(enabled ? (configuration.isPressed ? 0.76 : 1) : 0.38), in: RoundedRectangle(cornerRadius: 13))
            .contentShape(Rectangle())
    }
}

private struct Visor: NSViewRepresentable {
    class Pantalla: NSView {
        let imagen = AVPlayerLayer()
        override init(frame: NSRect) {
            super.init(frame: frame)
            wantsLayer = true
            imagen.videoGravity = .resizeAspect
            layer?.addSublayer(imagen)
        }
        required init?(coder: NSCoder) { fatalError() }
        override func layout() {
            super.layout()
            CATransaction.begin()
            CATransaction.setDisableActions(true)
            imagen.frame = bounds
            CATransaction.commit()
        }
    }
    let player: AVPlayer
    func makeNSView(context: Context) -> Pantalla {
        let view = Pantalla(frame: .zero)
        view.imagen.player = player
        return view
    }
    func updateNSView(_ view: Pantalla, context: Context) {}
}

private struct Pulpejo: View {
    var body: some View {
        ZStack {
            Circle().fill(.white.opacity(0.44)).frame(width: 199)
            RoundedRectangle(cornerRadius: 46)
                .fill(LinearGradient(colors: [Color(red: 0.98, green: 0.78, blue: 0.65), Color(red: 0.87, green: 0.52, blue: 0.39)],
                                     startPoint: .topLeading, endPoint: .bottomTrailing))
                .frame(width: 92, height: 238).offset(y: 53)
            ForEach(0..<2) { n in
                Path { path in
                    path.move(to: .init(x: 0, y: 0))
                    path.addQuadCurve(to: .init(x: 60, y: 0), control: .init(x: 26, y: 10))
                }.stroke(.brown.opacity(0.36), lineWidth: 2)
                    .frame(width: 60, height: 10).offset(y: 42 + CGFloat(n)*7)
            }
            ZStack {
                Circle().fill(.white.opacity(0.34)).frame(width: 50)
                Circle().stroke(.white, style: StrokeStyle(lineWidth: 2.5, dash: [5, 3])).frame(width: 52)
                Circle().fill(verde).frame(width: 10)
                Rectangle().fill(verde).frame(width: 66, height: 1.5).offset(x: 33)
                Circle().fill(verde).frame(width: 5).offset(x: 66)
            }.offset(y: -14)
        }.frame(width: 204, height: 204).clipShape(Circle())
    }
}

struct Interfaz: View {
    @ObservedObject var s: Sesion
    @FocusState private var escribir: Bool

    private var enPrueba: Bool { s.pantalla == .reproduciendo || s.pantalla == .responder }

    var body: some View {
        VStack(spacing: 0) {
            if !enPrueba { cabecera }
            switch s.pantalla {
            case .completado: resultado
            case .fallo: avisoError(s.aviso)
            case .bienvenida: if let e = s.actual { guia(e) }
            case .reproduciendo, .responder: if let e = s.actual { sala(e) }
            }
        }
        .frame(minWidth: 820, idealWidth: 970, maxWidth: .infinity, minHeight: 580, idealHeight: 670, maxHeight: .infinity)
        .background(papel).foregroundStyle(tinta).tint(verde).preferredColorScheme(.light)
        .onAppear { s.iniciar() }
        .onChange(of: enPrueba) { _, nueva in escribir = nueva }
        .onChange(of: s.indice) { _, _ in escribir = enPrueba }
    }

    private var cabecera: some View {
        HStack(spacing: 12) {
            Image(systemName: "drop.fill").font(.system(size: 19)).foregroundStyle(.white)
                .frame(width: 36, height: 36).background(verde, in: RoundedRectangle(cornerRadius: 11))
            Text("Capilar").font(.system(size: 21, weight: .bold))
            Rectangle().fill(.quaternary).frame(width: 1, height: 20)
            Text("Conteo mental").font(.system(size: 16, weight: .medium)).foregroundStyle(gris)
            Spacer()
            if let e = s.actual {
                Text("Bloque \(e.bloque.block) de \(s.programa.blocks.count)")
                    .font(.system(size: 14, weight: .semibold)).foregroundStyle(verde)
                    .padding(.horizontal, 14).padding(.vertical, 7).background(agua, in: Capsule())
            } else { Label("Finalizado", systemImage: "checkmark.circle.fill").foregroundStyle(verde) }
        }.padding(.horizontal, 32).frame(height: 74).background(.white)
            .overlay(alignment: .bottom) { Divider().opacity(0.5) }
    }

    private func paso(_ n: String, _ text: String) -> some View {
        HStack(alignment: .top, spacing: 12) {
            Text(n).font(.system(size: 14, weight: .bold)).foregroundStyle(verde)
                .frame(width: 26, height: 26).background(agua, in: Circle())
            Text(text).font(.system(size: 16)).lineSpacing(3).fixedSize(horizontal: false, vertical: true)
                .padding(.top, 2)
        }
    }

    private func guia(_ e: Ensayo) -> some View {
        let reanudar = e.posicion > 0 || s.pendiente
        return HStack(spacing: 40) {
            VStack(spacing: 16) {
                Spacer()
                Pulpejo()
                Text("El pulpejo").font(.system(size: 22, weight: .bold))
                Text("Sigue la yema que recibe la presión aunque se vean otros dedos o guantes.")
                    .font(.system(size: 15)).multilineTextAlignment(.center).lineSpacing(3)
                    .foregroundStyle(gris).frame(maxWidth: 230).fixedSize(horizontal: false, vertical: true)
                Spacer()
            }.frame(width: 272).frame(maxHeight: .infinity).background(agua, in: RoundedRectangle(cornerRadius: 24))
            VStack(alignment: .leading, spacing: 19) {
                Text(s.indice == 0 ? "Vídeos simulados  ·  Velocidad real" : "\(s.indice) de \(s.orden.count) respuestas guardadas")
                    .font(.system(size: 15, weight: .semibold)).foregroundStyle(verde)
                Text(reanudar ? "Retoma tu prueba" : s.indice > 0 ? "Pausa entre bloques" : "Solo cuenta los segundos")
                    .font(.system(size: 29, weight: .bold))
                paso("1", "Cuenta mentalmente desde que el dedo que presiona empieza a retirarse hasta que vuelva el 90 % del color.")
                paso("2", "Escribe los segundos y pulsa Intro. El siguiente vídeo aparecerá solo.")
                Text("No tienes que marcar ningún instante. Puedes responder mientras se reproduce el vídeo o después.")
                    .font(.system(size: 15)).foregroundStyle(gris).lineSpacing(3).fixedSize(horizontal: false, vertical: true)
                if s.pendiente {
                    Text(s.aviso.isEmpty ? "Se interrumpió la reproducción. Volverás a ver esa toma." : s.aviso)
                        .font(.system(size: 14, weight: .medium)).foregroundStyle(verde).fixedSize(horizontal: false, vertical: true)
                }
                Button { s.reproducir() } label: {
                    Label(reanudar ? "Continuar" : (s.indice == 0 ? "Ver el primer vídeo" : "Ver el siguiente bloque"), systemImage: "play.fill")
                }.buttonStyle(Primario())
                Label("Bloques de 10 vídeos. Avance guardado en este Mac.", systemImage: "lock.fill")
                    .font(.system(size: 13)).foregroundStyle(gris).fixedSize(horizontal: false, vertical: true)
            }.frame(maxWidth: 462, alignment: .leading)
        }.padding(.horizontal, 32).padding(.vertical, 26).frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private func sala(_ e: Ensayo) -> some View {
        HStack(spacing: 48) {
            ZStack {
                RoundedRectangle(cornerRadius: 16).fill(.black.opacity(0.23))
                Visor(player: s.player)
                if s.pantalla == .responder {
                    Label("Vídeo terminado", systemImage: "checkmark.circle")
                        .font(.system(size: 16, weight: .medium)).foregroundStyle(agua)
                }
            }.aspectRatio(9/16, contentMode: .fit)
            VStack(alignment: .leading, spacing: 20) {
                Text("Bloque \(e.bloque.block)   /   Vídeo \(e.posicion + 1) de \(e.bloque.clips.count)")
                    .font(.system(size: 15, weight: .semibold)).foregroundStyle(agua)
                Text("¿Cuánto contaste?").font(.system(size: 28, weight: .bold))
                HStack {
                    TextField("", text: $s.texto, prompt: Text("Segundos").foregroundColor(gris))
                        .textFieldStyle(.plain).font(.system(size: 25).monospacedDigit())
                        .accessibilityLabel("Segundos contados").focused($escribir).onSubmit { s.enviar() }
                        .frame(height: 42).tint(verde)
                    Text("s").font(.title2).foregroundStyle(gris)
                }.padding(.horizontal, 16).padding(.vertical, 8).foregroundStyle(tinta)
                    .background(.white, in: RoundedRectangle(cornerRadius: 12))
                Text(!s.texto.isEmpty && s.tiempo == nil ? "Escribe un número positivo de hasta 40 segundos." : "Puedes usar coma o punto decimal.")
                    .foregroundStyle(agua).font(.system(size: 14)).frame(height: 34, alignment: .topLeading)
                Button { s.enviar() } label: {
                    HStack {
                        Text(e.posicion == e.bloque.clips.count-1 ? "Guardar bloque" : "Guardar y seguir")
                        Spacer()
                        Text("Intro").font(.system(size: 13, weight: .medium))
                        Image(systemName: "return")
                    }.font(.system(size: 16, weight: .semibold)).padding(.horizontal, 17).frame(height: 49)
                        .foregroundStyle(tinta).background(agua.opacity(s.tiempo == nil ? 0.55 : 1), in: RoundedRectangle(cornerRadius: 12))
                        .contentShape(Rectangle())
                }.buttonStyle(.plain).disabled(s.tiempo == nil)
                Button("No puedo estimarlo · Omitir") { s.omitir() }.buttonStyle(.plain)
                    .font(.system(size: 14, weight: .medium)).underline()
                    .disabled(!s.texto.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
            }.frame(width: 310, alignment: .leading)
        }.padding(.vertical, 20).padding(.horizontal, 32)
            .frame(maxWidth: .infinity, maxHeight: .infinity).foregroundStyle(.white).background(tinta)
            .onAppear { escribir = true }
    }

    private var resultado: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack {
                Text("Tus resultados").font(.title.bold())
                Spacer()
                Button("Abrir informe y CSV en Finder") { NSWorkspace.shared.open(s.almacen.carpeta) }
                    .controlSize(.large)
            }
            ScrollView {
                Text(s.informe).font(.system(size: 15)).lineSpacing(5).textSelection(.enabled)
                    .frame(maxWidth: .infinity, alignment: .leading).padding(26)
            }.background(.white, in: RoundedRectangle(cornerRadius: 16))
        }.padding(28)
    }
}

func avisoError(_ text: String) -> some View {
    VStack(spacing: 18) {
        Image(systemName: "exclamationmark.circle").font(.largeTitle)
        Text("Se detuvo la prueba").font(.title2.bold())
        Text(text).fixedSize(horizontal: false, vertical: true)
        Text("Vuelve a abrir la app para recuperar el último registro guardado.")
    }.padding(35).frame(minWidth: 560, minHeight: 380)
}

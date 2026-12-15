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

    var body: some View {
        VStack(spacing: 0) {
            if s.pantalla != .reproduciendo { cabecera }
            switch s.pantalla {
            case .completado: resultado
            case .fallo: avisoError(s.aviso)
            default:
                if let e = s.actual {
                    switch s.pantalla {
                    case .bienvenida: guia(e)
                    case .listo, .reproduciendo: sala(e)
                    case .responder: respuesta(e)
                    default: EmptyView()
                    }
                }
            }
        }
        .frame(minWidth: 860, idealWidth: 970, maxWidth: .infinity, minHeight: 610, idealHeight: 680, maxHeight: .infinity)
        .background(papel).foregroundStyle(tinta).tint(verde).preferredColorScheme(.light)
        .onAppear { s.iniciar(); escribir = s.pantalla == .responder && !s.reloj }
        .onChange(of: s.pantalla) { _, new in escribir = new == .responder && !s.reloj }
    }

    private var cabecera: some View {
        HStack(spacing: 12) {
            Image(systemName: "drop.fill").font(.system(size: 19)).foregroundStyle(.white)
                .frame(width: 36, height: 36).background(verde, in: RoundedRectangle(cornerRadius: 11))
            Text("Capilar").font(.system(size: 21, weight: .bold))
            Rectangle().fill(.quaternary).frame(width: 1, height: 20)
            Text("Observador").font(.system(size: 16, weight: .medium)).foregroundStyle(gris)
            Spacer()
            if let e = s.actual {
                Text("Sesión \(e.bloque.session) de 2").font(.system(size: 14, weight: .medium)).foregroundStyle(gris)
                Text(e.bloque.practica ? "Práctica" : "Bloque \(e.bloque.block) de 10")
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
        let practica = e.bloque.practica
        let reanudar = e.posicion > 0 || s.pendiente
        return HStack(spacing: 44) {
            VStack(spacing: 16) {
                Spacer()
                Pulpejo()
                Text("El pulpejo").font(.system(size: 22, weight: .bold))
                Text("Sigue la yema que recibe la presión, incluso si se ven otros dedos o guantes.")
                    .font(.system(size: 15)).multilineTextAlignment(.center).lineSpacing(3)
                    .foregroundStyle(gris).frame(maxWidth: 231).fixedSize(horizontal: false, vertical: true)
                Spacer()
            }.frame(width: 294).frame(maxHeight: .infinity).background(agua, in: RoundedRectangle(cornerRadius: 24))
            VStack(alignment: .leading, spacing: 17) {
                Text(reanudar ? "Continuar donde quedaste" : s.sesionNueva ? "Primera sesión completada" :
                     practica ? "Práctica sin puntuación" : e.bloque.block == 1 ? "Práctica completada" : "Pausa entre bloques")
                    .font(.system(size: 15, weight: .semibold)).foregroundStyle(verde)
                Text(e.metodo.nombre).font(.system(size: 32, weight: .bold))
                if s.sesionNueva {
                    Text("Para reducir el efecto de memoria, conviene dejar unas 48 horas antes de la segunda sesión. Puedes cerrar la app y volver después.")
                        .font(.system(size: 15, weight: .medium)).fixedSize(horizontal: false, vertical: true)
                }
                paso("1", "Mira el color inicial. " + (s.reloj ? "Pulsa espacio" : "Empieza a contar mentalmente") + " en cuanto el dedo que presiona empiece a retirarse.")
                paso("2", "Cuando estimes que ha vuelto el 90 % del color, " + (s.reloj ? "pulsa espacio otra vez para parar el reloj." : "pulsa espacio para cerrar el vídeo."))
                paso("3", s.reloj ? "Confirma el tiempo o indica si no pudiste medir. El cronómetro estará a la vista." : "Escribe los segundos que contaste, sin mirar un reloj. También puedes indicar que no pudiste medir.")
                let restantes = e.bloque.clips.count-e.posicion
                Button { s.preparar() } label: {
                    HStack {
                        Text(reanudar ? "Retomar" : practica ? "Practicar" : "Empezar bloque")
                        Text("·   \(restantes) \(restantes == 1 ? "vídeo" : "vídeos")")
                        Image(systemName: "arrow.right")
                    }
                }.buttonStyle(Primario())
                Label("Avance guardado en este Mac. Resultados al terminar.", systemImage: "lock.fill")
                    .font(.system(size: 13)).foregroundStyle(gris).fixedSize(horizontal: false, vertical: true)
            }.frame(maxWidth: 466, alignment: .leading)
        }.padding(.horizontal, 36).padding(.vertical, 30).frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private func posicion(_ e: Ensayo) -> String {
        (e.bloque.practica ? "Práctica" : "Vídeo") + "   \(e.posicion + 1) de \(e.bloque.clips.count)"
    }

    private func sala(_ e: Ensayo) -> some View {
        let jugando = s.pantalla == .reproduciendo
        return HStack(spacing: 34) {
            ZStack {
                RoundedRectangle(cornerRadius: 16).fill(.black.opacity(0.30))
                Visor(player: s.player)
                if !jugando {
                    Image(systemName: "play.circle").font(.system(size: 55, weight: .thin)).foregroundStyle(.white.opacity(0.55))
                }
            }.aspectRatio(9/16, contentMode: .fit)
            VStack(alignment: .leading, spacing: 21) {
                Text(posicion(e)).font(.system(size: 15, weight: .semibold)).foregroundStyle(agua)
                Text(e.metodo.nombre).font(.system(size: 27, weight: .bold))
                if s.reloj {
                    if let inicio = s.registro.actual.inicio, jugando {
                        TimelineView(.periodic(from: .now, by: 1.0/30)) { _ in
                            digitos(ProcessInfo.processInfo.systemUptime - inicio.reloj)
                        }
                    } else { digitos(0) }
                }
                Text(s.reloj ? s.marcado && jugando ? "Detén el cronómetro al recuperar el 90 % del color." :
                        "Inicia el cronómetro al primer movimiento de retirada." :
                        "Cuenta desde la retirada. Pulsa espacio al recuperar el 90 % del color.")
                    .font(.system(size: 17)).lineSpacing(4).fixedSize(horizontal: false, vertical: true)
                if jugando {
                    Button { s.marcar() } label: {
                        Label(s.reloj ? (s.marcado ? "Parar" : "Iniciar") : "Ya conté", systemImage: "space")
                            .frame(maxWidth: .infinity, minHeight: 49)
                            .background(agua, in: RoundedRectangle(cornerRadius: 13)).contentShape(Rectangle())
                    }.buttonStyle(.plain).foregroundStyle(tinta).font(.system(size: 17, weight: .semibold))
                    Text("Barra espaciadora o clic").foregroundStyle(agua).font(.system(size: 14))
                    Button("Terminar sin medir") { s.terminarVideo() }
                        .buttonStyle(.plain).font(.system(size: 14, weight: .medium)).underline()
                } else {
                    if s.pendiente {
                        Text(s.aviso.isEmpty ? "Se registró una interrupción. Repite esta toma." : s.aviso)
                            .foregroundStyle(.orange).fixedSize(horizontal: false, vertical: true)
                    }
                    Button { s.reproducir() } label: { Label("Ver vídeo", systemImage: "play.fill") }
                        .buttonStyle(Primario()).keyboardShortcut(.return, modifiers: [])
                    Text("Una reproducción a velocidad real.").foregroundStyle(agua).font(.system(size: 14))
                }
            }.frame(width: 310, alignment: .leading)
        }.padding(.vertical, 24).padding(.horizontal, 32)
            .frame(maxWidth: .infinity, maxHeight: .infinity).foregroundStyle(.white).background(tinta)
    }

    private func digitos(_ t: Double) -> some View {
        Text(segundos(max(0,t))).font(.system(size: 50, weight: .medium, design: .rounded))
            .monospacedDigit().foregroundStyle(agua).frame(height: 63)
    }

    private func respuesta(_ e: Ensayo) -> some View {
        VStack(alignment: .leading, spacing: 18) {
            Text(posicion(e) + "    /    " + e.metodo.nombre).font(.system(size: 15, weight: .semibold)).foregroundStyle(verde)
            if s.reloj {
                if let n = s.tiempo {
                    Text("Tiempo registrado").font(.system(size: 27, weight: .bold))
                    Text(segundos(n)).font(.system(size: 42, weight: .medium, design: .rounded)).monospacedDigit()
                } else {
                    Text("Sin dos pulsaciones").font(.system(size: 27, weight: .bold))
                    Text("Indica qué ocurrió en esta toma.").font(.system(size: 17))
                }
            } else {
                Text("¿Cuánto contaste?").font(.system(size: 29, weight: .bold))
                HStack {
                    TextField("Segundos", text: $s.texto).textFieldStyle(.plain).font(.system(size: 24).monospacedDigit())
                        .focused($escribir).frame(height: 39).onSubmit { s.responder(.tiempo) }
                    Text("s").font(.title2).foregroundStyle(gris)
                }.padding(.horizontal, 16).padding(.vertical, 8).background(papel, in: RoundedRectangle(cornerRadius: 10))
                    .overlay(RoundedRectangle(cornerRadius: 10).stroke(verde))
                Text(!s.texto.isEmpty && s.tiempo == nil ? "Introduce un número positivo de hasta 40 segundos." :
                     "Puedes usar coma o punto decimal.").foregroundStyle(gris)
            }
            if !s.reloj || s.tiempo != nil {
                Button { s.responder(.tiempo) } label: {
                    Label("Guardar y continuar", systemImage: "checkmark")
                }.buttonStyle(Primario()).disabled(s.tiempo == nil)
            }
            Divider()
            Text("Si no tienes una medida fiable").font(.system(size: 14, weight: .medium)).foregroundStyle(gris)
            HStack(spacing: 10) {
                Button("Sin cambio de color") { s.responder(.sinCambio) }
                Button("No evaluable") { s.responder(.noEvaluable) }
                if s.reloj { Button("Pulsé mal") { s.responder(.errorDePulsacion) } }
            }.controlSize(.large)
            Text("Al elegir una opción, la respuesta queda guardada y se cierra esta toma.")
                .foregroundStyle(gris).font(.system(size: 13))
        }.padding(36).frame(width: 584, alignment: .leading).background(.white, in: RoundedRectangle(cornerRadius: 22))
            .frame(maxWidth: .infinity, maxHeight: .infinity)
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

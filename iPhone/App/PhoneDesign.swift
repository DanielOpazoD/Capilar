import SwiftUI

enum Palette {
  static let ink = Color(red: 0.035, green: 0.18, blue: 0.22)
  static let sea = Color(red: 0.0, green: 0.40, blue: 0.37)
  static let mist = Color(red: 0.935, green: 0.964, blue: 0.957)
  static let jade = Color(red: 0.46, green: 0.93, blue: 0.80)
  static let line = Color(red: 0.84, green: 0.90, blue: 0.89)
  static let muted = Color(red: 0.28, green: 0.39, blue: 0.42)
  static let amber = Color(red: 0.52, green: 0.27, blue: 0.035)
  static let honey = Color(red: 1, green: 0.946, blue: 0.85)
}

struct AppMark: View {
  var body: some View {
    ZStack {
      Palette.ink
      GeometryReader { geo in
        let s = min(geo.size.width, geo.size.height)
        RoundedRectangle(cornerRadius: 0.125 * s)
          .stroke(Palette.jade.opacity(0.56), lineWidth: s * 0.035)
          .padding(s * 0.195)
        Path { p in
          p.move(to: .init(x: s * 0.11, y: s * 0.53))
          for (x, y) in [(0.30,0.53), (0.41,0.67), (0.51,0.31), (0.59,0.53), (0.89,0.53)] {
            p.addLine(to: .init(x: x*s, y: y*s))
          }
        }.stroke(Palette.jade, style: StrokeStyle(lineWidth: s * 0.061, lineCap: .round, lineJoin: .round))
      }
    }.accessibilityHidden(true)
  }
}

struct FocusCorners: Shape {
  func path(in rect: CGRect) -> Path {
    var p = Path()
    let d = min(rect.width, rect.height) * 0.18
    for x in [rect.minX, rect.maxX] {
      for y in [rect.minY, rect.maxY] {
        let corner = CGPoint(x: x, y: y)
        let end = CGPoint(x: x + (x == rect.minX ? d : -d), y: y)
        p.move(to: CGPoint(x: x, y: y + (y == rect.minY ? d : -d)))
        p.addArc(tangent1End: corner, tangent2End: end, radius: d * 0.5)
        p.addLine(to: end)
      }
    }
    return p
  }
}

/// Esquema de encuadre. Los surcos son geométricos y no provienen de una huella.
struct PadGuide: View {
  var body: some View {
    Canvas { ctx, size in
      ctx.scaleBy(x: size.width/134, y: size.height/190)
      var finger = Path()
      finger.move(to: CGPoint(x: 19, y: 201))
      finger.addCurve(to: CGPoint(x: 18, y: 76), control1: CGPoint(x: 27, y: 128), control2: CGPoint(x: 18, y: 119))
      finger.addCurve(to: CGPoint(x: 67, y: 17), control1: CGPoint(x: 16, y: 36), control2: CGPoint(x: 40, y: 17))
      finger.addCurve(to: CGPoint(x: 116, y: 76), control1: CGPoint(x: 94, y: 17), control2: CGPoint(x: 118, y: 36))
      finger.addCurve(to: CGPoint(x: 115, y: 201), control1: CGPoint(x: 116, y: 121), control2: CGPoint(x: 108, y: 128))
      ctx.fill(finger, with: .linearGradient(Gradient(colors: [Palette.sea, Palette.ink]),
                    startPoint: CGPoint(x: 50, y: 0), endPoint: CGPoint(x: 50, y: 190)))
      ctx.stroke(finger, with: .color(Palette.jade.opacity(0.78)), lineWidth: 1.4)
      for i in 0..<7 {
        let d = Double(i)*4.8
        let ellipse = Path(ellipseIn: CGRect(x: 62-d, y: 70-d*1.09, width: 10+2*d, height: 12+d*2.28))
        ctx.stroke(ellipse.trimmedPath(from: 0.02, to: 0.92), with: .color(Palette.jade.opacity(0.42)), lineWidth: 1.1)
      }
      for j in [136.0, 143.0] {
        var crease = Path()
        crease.move(to: CGPoint(x: 34, y: j))
        crease.addQuadCurve(to: CGPoint(x: 100,y: j-4), control: CGPoint(x: 63,y: j-11))
        ctx.stroke(crease, with: .color(Palette.jade.opacity(0.54)), lineWidth: 1.25)
      }
      ctx.stroke(FocusCorners().path(in: CGRect(x: 5,y: 8,width: 124,height: 150)),
                 with: .color(Palette.jade), style: StrokeStyle(lineWidth: 2.5,lineCap: .round))
      ctx.fill(Path(ellipseIn: CGRect(x: 60,y: 69,width: 14,height: 14)),with: .color(Palette.jade))
    }.aspectRatio(134.0/190.0, contentMode: .fit).accessibilityHidden(true)
  }
}

struct WideAction: ButtonStyle {
  var light = false
  func makeBody(configuration: Configuration) -> some View {
    configuration.label.font(.headline).padding(.horizontal, 16)
      .frame(maxWidth: .infinity, minHeight: 56)
      .foregroundStyle(light ? Palette.sea : Color.white)
      .background(light ? Color.white : Palette.sea, in: RoundedRectangle(cornerRadius: 17))
      .opacity(configuration.isPressed ? 0.7 : 1)
  }
}

struct HomePanel: View {
  let record, photos, files, guide, example, lab: () -> Void
  @Environment(\.dynamicTypeSize) private var size
  var body: some View {
    VStack(alignment: .leading, spacing: 21) {
      HStack(spacing: 10) {
        AppMark().frame(width: 40,height: 40).clipShape(RoundedRectangle(cornerRadius: 12))
        Text("Capilar").font(.title.bold()).tracking(-0.8)
        Spacer(minLength: 0)
        Button(action: guide) {
          Label("Guía", systemImage: "questionmark.circle").font(.subheadline.weight(.semibold))
            .frame(minHeight: 44)
        }.foregroundStyle(Palette.sea)
      }
      VStack(spacing: 12) {
        HStack(spacing: 0) {
          VStack(alignment: .leading, spacing: 12) {
            Text("RELLENO CAPILAR").font(.caption2.bold()).tracking(1.45)
              .foregroundStyle(Palette.jade)
            Text("Enfoca el\npulpejo").font(.title.bold()).tracking(-0.7)
            Text("Muestra la yema y el primer pliegue del dedo.").font(.subheadline)
              .foregroundStyle(.white.opacity(0.90)).lineSpacing(1)
          }.fixedSize(horizontal: false, vertical: true).padding(20)
          Spacer(minLength: 0)
          if !size.isAccessibilitySize {
            PadGuide().frame(maxWidth: 120).padding(.top, 10).padding(.trailing, 14)
          }
        }.frame(maxWidth: .infinity, minHeight: 191, alignment: .leading)
          .foregroundStyle(.white).background(Palette.ink).clipShape(RoundedRectangle(cornerRadius: 24))
        Button(action: record) {
          Label("Grabar video",systemImage: "video.fill")
        }.buttonStyle(WideAction())
      }
      VStack(alignment: .leading, spacing: 10) {
        Text("Importar un video").font(.headline)
        VStack(spacing: 0) {
          row("Fotos", "photo.on.rectangle.angled", photos)
          Divider().padding(.leading,64)
          row("Archivos", "folder", files)
        }.background(.white, in: RoundedRectangle(cornerRadius: 18))
        Text("Usa el original a velocidad normal, de hasta 40 s.").font(.footnote)
          .foregroundStyle(Palette.muted).fixedSize(horizontal: false, vertical: true)
      }
      Button(action: example) {
        HStack(spacing: 12) {
          Image(systemName: "play.circle.fill").font(.title2)
          Text("Probar con una simulación").font(.subheadline.bold())
        }.frame(maxWidth: .infinity, minHeight: 46)
      }.buttonStyle(.plain).foregroundStyle(Palette.sea)
      Button(action: lab) {
        Label("Prueba de cámara · Laboratorio",systemImage:"camera.metering.matrix")
          .font(.subheadline).frame(maxWidth:.infinity,minHeight:44)
      }.buttonStyle(.plain).foregroundStyle(Palette.sea)
      VStack(spacing: 6) {
        Label("Análisis local en el iPhone", systemImage: "lock.fill").font(.footnote.bold())
        Text("Uso experimental · Sin validación clínica").font(.caption)
      }.multilineTextAlignment(.center).foregroundStyle(Palette.muted).frame(maxWidth: .infinity)
    }.foregroundStyle(Palette.ink).padding(.horizontal, 20).padding(.vertical, 18)
  }

  private func row(_ label: String, _ icon: String, _ action: @escaping () -> Void) -> some View {
    Button(action: action) {
      HStack(spacing: 12) {
        Image(systemName: icon).font(.title3.weight(.medium)).foregroundStyle(Palette.sea)
          .frame(width: 36,height: 36).background(Palette.mist,in:RoundedRectangle(cornerRadius: 10))
        Text(label).font(.body.weight(.medium))
        Spacer()
        Image(systemName: "chevron.right").font(.footnote.bold()).foregroundStyle(Palette.muted)
      }.padding(.vertical,14).padding(.horizontal,16).contentShape(Rectangle())
    }.buttonStyle(.plain)
  }
}

struct Instructions: View {
  @Environment(\.dismiss) private var dismiss
  var body: some View {
    NavigationStack {
      ScrollView {
        VStack(alignment: .leading, spacing: 22) {
          step(1, "Prepara la toma", "Usa luz difusa y apoya la mano. Coloca la yema en el círculo y deja visible el primer pliegue. La guía revisa la luz del centro antes de grabar. Comprueba también el enfoque y evita mostrar datos personales.")
          step(2, "Graba el reposo", "Deja la yema descubierta durante 1 a 2 s al comenzar. Solo el dedo que presiona puede llevar guante.")
          step(3, "Presiona y suelta", "Aplica la presión de tu protocolo. Retira el dedo sin arrastrar el que observas. El reloj comienza con el primer movimiento de retirada.")
          step(4, "Espera antes de parar", "Mantén el encuadre 10 s después de soltar. Si el color aún cambia a los 5 s, graba 15 s tras soltar. Máximo total de 40 s.")
          step(5, "Revisa el resultado", "El T90 mide el tiempo hasta recuperar el 90 % del cambio de color estimado. Revisa el círculo sobre la yema. El resumen limita las cifras prolongadas a 10 s, o a 8 s si la toma termina antes de los 10 s. Una lectura sin confirmar no demuestra un relleno prolongado.")
          Text("Uso de investigación. No uses el resultado para tomar decisiones clínicas. El intervalo puede excluir el tiempo real.").font(.callout.bold())
          Text("Capilar analiza el video en este dispositivo y descarta su copia temporal al cerrar la lectura. Fotos o Archivos pueden descargar el original desde iCloud. Exporta datos solo si tienes autorización.")
            .font(.footnote).foregroundStyle(Palette.muted)
          Text("Motor de pulpejo " + PhoneReading.version).font(.caption)
        }.padding(22).foregroundStyle(Palette.ink)
      }.background(Palette.mist).navigationTitle("Guía de grabación")
        .toolbar { Button("Listo") { dismiss() } }
    }.tint(Palette.sea)
  }
  private func step(_ n: Int, _ title: String, _ text: String) -> some View {
    HStack(alignment: .top, spacing: 14) {
      Text(String(n)).font(.headline).frame(width: 30, height: 30).foregroundStyle(.white)
        .background(Palette.sea, in: Circle())
      VStack(alignment: .leading, spacing: 5) {
        Text(title).font(.headline)
        Text(text).font(.callout).fixedSize(horizontal: false, vertical: true)
      }
    }
  }
}

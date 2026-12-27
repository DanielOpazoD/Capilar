import SwiftUI

struct ReadingSummary: View {
  let reading: PhoneReading
  let simulation: Bool

  var body: some View {
    VStack(alignment: .leading, spacing: 14) {
      VStack(alignment: .leading, spacing: 8) {
        Text(simulation ? "SIMULACIÓN  ·  PULPEJO" : "PULPEJO  ·  T90")
          .font(.caption.bold()).tracking(1.45).foregroundStyle(Palette.jade)
        let window = reading.measurement.pulpWindow
        if let title = window.title, let note = window.note {
          value(title)
          Text(note).font(.subheadline)
        } else if let s = reading.seconds {
          value(PhoneReading.format(s) + " s")
          Text("Intervalo estimado de " + reading.interval).font(.subheadline)
        } else {
          value(reading.interval)
          Text("Solo intervalo estimado").font(.subheadline)
        }
        Divider().overlay(Color.white.opacity(0.3))
        Label(window == .ordinary ? reading.status : "Desde la retirada · experimental",systemImage: "waveform.path.ecg").font(.subheadline.bold())
          .foregroundStyle(Palette.jade)
      }.monospacedDigit().padding(21).frame(maxWidth: .infinity,alignment: .leading)
        .foregroundStyle(.white).background(Palette.ink,in: RoundedRectangle(cornerRadius: 22))
      if !reading.warnings.isEmpty {
        VStack(alignment: .leading, spacing: 7) {
          ForEach(reading.warnings,id: \.self) { w in
            HStack(alignment: .firstTextBaseline, spacing: 8) {
              Image(systemName: "exclamationmark.triangle")
              Text(w).fixedSize(horizontal: false, vertical: true)
            }
          }
        }.frame(maxWidth: .infinity,alignment: .leading).font(.subheadline.weight(.medium))
          .foregroundStyle(Palette.amber).padding(15).background(Palette.honey,in: RoundedRectangle(cornerRadius: 16))
      }
    }
  }

  private func value(_ text: String) -> some View {
    Text(text).font(.system(.largeTitle, design: .rounded, weight: .bold)).lineLimit(1)
      .minimumScaleFactor(0.63).accessibilityLabel("T90 " + text)
  }
}

struct RecoveryPlot: View {
  let reading: PhoneReading
  let position: Double

  private func trace(_ ctx: inout GraphicsContext, size: CGSize) {
    let m = reading.measurement
    let width = max(1, size.width - 51)
    let height = max(20, size.height - 43)
    let duration = reading.length - m.clockStart
    guard duration > 0 else { return }
    func x(_ time: Double) -> CGFloat { 36 + width * time / duration }
    func y(_ pct: Double) -> CGFloat { 8 + height * (1.15 - pct / 100) / 1.25 }
    func line(_ a: CGPoint,_ b: CGPoint, _ color: Color, dash: [CGFloat] = []) {
      var path = Path()
      path.move(to: a)
      path.addLine(to: b)
      ctx.stroke(path,with: .color(color),style: StrokeStyle(lineWidth: 1,dash:dash))
    }
    for tick in [0,50,90] {
      let pct = Double(tick)
      let col = tick == 90 ? Palette.amber : Palette.muted
      ctx.draw(Text("\(tick)%").font(.caption2).foregroundStyle(col),
               at: CGPoint(x: 31,y: y(pct)), anchor:.trailing)
      line(CGPoint(x:x(0),y:y(pct)),CGPoint(x:x(duration),y:y(pct)),
           tick == 90 ? col : Palette.line,dash: tick == 90 ? [4,3] : [])
    }
    for n in 0...3 {
      let t = Double(n)*duration/3
      ctx.draw(Text(n == 0 ? "0 s" : PhoneReading.format(t)).font(.caption2.monospacedDigit())
          .foregroundStyle(Palette.muted), at: CGPoint(x:x(t), y:size.height-14))
    }
    let low = min(duration,reading.quality.crossing.lower)
    let high = min(duration,reading.quality.crossing.upper)
    let band = CGRect(x:x(low),y:8,width:max(0,x(high)-x(low)),height:height)
    ctx.fill(Path(band),with: .color(Palette.sea.opacity(0.09)))
    var path = Path()
    for i in m.c.start..<m.t.count {
      let p = CGPoint(x:x(m.t[i]-m.clockStart),y:y(m.percent(i)))
      if i == m.c.start { path.move(to:p) } else { path.addLine(to:p) }
    }
    ctx.drawLayer { layer in
      layer.clip(to: Path(CGRect(x:35,y:0,width:width+2,height:height+8)))
      layer.stroke(path,with:.color(Palette.sea),style:StrokeStyle(lineWidth:2.7,lineJoin:.round))
    }
    if let point = reading.seconds {
      ctx.fill(Path(ellipseIn:CGRect(x:x(point)-4,y:y(90)-4,width:8,height:8)),
               with:.color(Palette.ink))
    }
    if position >= m.clockStart {
      let pos = x(min(duration,position - m.clockStart))
      line(CGPoint(x:pos,y:8),CGPoint(x:pos,y:height+8),Palette.ink.opacity(0.68))
    }
  }

  var body: some View {
    VStack(alignment: .leading, spacing: 10) {
      Text("Recuperación del color").font(.headline)
      Canvas { ctx, size in trace(&ctx, size: size) }.frame(height: 168)
        .accessibilityLabel("Recuperación desde la retirada. Intervalo de T90 de " + reading.interval)
      Text("Segundos desde el inicio de la retirada. La franja marca el intervalo estimado, recortado a la duración del video.")
        .font(.footnote).foregroundStyle(Palette.muted)
      Text("El T90 es el tiempo hasta recuperar el 90 % del cambio de color, desde el tono más pálido visible hasta el color final estimado.")
        .font(.footnote).foregroundStyle(Palette.muted)
      if let accepted = reading.measurement.halfSecondCandidate {
        DisclosureGroup("Revisión experimental · 0,50 s") {
          VStack(alignment: .leading, spacing: 6) {
            Text(accepted ? "T90 observado de " + PhoneReading.format(reading.quality.crossing.value) + " s"
                          : "Esta revisión solo admite el intervalo de " + reading.interval)
              .font(.headline.monospacedDigit())
            if reading.measurement.localConsensus == true {
              Text(LocalConsensus.explanation).font(.footnote).fixedSize(horizontal:false,vertical:true)
            } else if let evidence = reading.measurement.crossingEvidence {
              Text(evidence.explanation).font(.footnote).fixedSize(horizontal:false,vertical:true)
            }
            Text("Un reflejo puede simular una recuperación aunque las zonas coincidan. El objetivo de error inferior a 0,50 s se evaluó en simulaciones. Se desconoce el error de esta toma y se conserva el resultado principal.")
          }.font(.footnote).frame(maxWidth: .infinity, alignment: .leading).padding(.vertical,6)
        }.font(.subheadline.bold())
      }
      if reading.seconds == nil, let support = reading.measurement.pointSupport,
         support.proposed, (5...10).contains(reading.quality.crossing.value) {
        DisclosureGroup("Comparación experimental") {
          Text("Cruce observado de " + PhoneReading.format(reading.quality.crossing.value) +
               " s. La comparación se entrenó con simulaciones. Se conserva el intervalo como resultado.")
            .font(.footnote).padding(.vertical,6)
        }.font(.subheadline.bold())
      }
    }.frame(maxWidth: .infinity,alignment: .leading).padding(18)
      .background(.white,in: RoundedRectangle(cornerRadius: 18))
  }
}

#if os(iOS)
import AVFoundation
import UniformTypeIdentifiers
import UIKit

private struct DataSheet: FileDocument {
  static var readableContentTypes: [UTType] { [.commaSeparatedText] }
  let contents: Data
  init(_ csv: String) { contents = Data(csv.utf8) }
  init(configuration: ReadConfiguration) throws { contents = configuration.file.regularFileContents ?? Data() }
  func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper {
    FileWrapper(regularFileWithContents: contents)
  }
}

private final class VideoLayer: UIView {
  override class var layerClass: AnyClass { AVPlayerLayer.self }
  var video: AVPlayerLayer { layer as! AVPlayerLayer }
}

private struct VideoSurface: UIViewRepresentable {
  let player: AVPlayer
  func makeUIView(context: Context) -> VideoLayer {
    let view = VideoLayer()
    view.video.videoGravity = .resizeAspect
    view.video.player = player
    return view
  }
  func updateUIView(_ view: VideoLayer, context: Context) {
    if view.video.player !== player { view.video.player = player }
  }
  static func dismantleUIView(_ view: VideoLayer, coordinator: ()) { view.video.player = nil }
}

struct ReadingPanel: View {
  let movie: PhoneMovie
  let reading: PhoneReading
  let close: () -> Void
  @Environment(\.scenePhase) private var scene
  @State private var player = AVPlayer()
  @State private var position = 0.0
  @State private var playing = false
  @State private var observer: Any?
  @State private var export = false
  @State private var document: DataSheet?
  @State private var exportFailed = false
  @State private var exporting = false
  private var m: Measurement { reading.measurement }

  var body: some View {
    VStack(alignment: .leading, spacing: 16) {
      HStack {
        Button(action: close) { Label("Inicio", systemImage: "chevron.left") }.frame(minHeight: 44)
        Spacer()
        Text(movie.source.rawValue).font(.subheadline.weight(.medium))
      }
      ReadingSummary(reading:reading, simulation:movie.source == .demo)
      video
      RecoveryPlot(reading:reading,position:position)
      VStack(alignment: .leading, spacing: 9) {
        Text("Solo para investigación").font(.headline)
        Text("El intervalo puede excluir el tiempo real. La lectura no está validada para decisiones clínicas.").font(.footnote)
        Text("El CSV incluye los cálculos internos, incluso cuando solo se admite un intervalo. No incluye el video.").font(.footnote)
        Button {
          let simulated = movie.source == .demo
          exporting = true
          Task {
            let csv = await Task.detached(priority:.userInitiated) { [reading] in
              reading.csv(simulation:simulated)
            }.value
            document = DataSheet(csv)
            exporting = false
            export = true
          }
        } label: { Label("Exportar CSV",systemImage:"square.and.arrow.up") }
          .buttonStyle(WideAction(light:true)).disabled(exporting)
        Text("Motor " + PhoneReading.version).font(.caption2).foregroundStyle(Palette.muted)
      }
      Button("Cerrar lectura", action: close).buttonStyle(WideAction())
    }.foregroundStyle(Palette.ink).padding(.horizontal,20).padding(.bottom,20)
      .onAppear(perform: open)
      .onDisappear(perform: stop)
      .onChange(of: scene) { _, phase in if phase != .active { pause() } }
      .fileExporter(isPresented:$export, document:document,contentType:.commaSeparatedText,
                    defaultFilename: movie.source == .demo ? "Capilar-Simulacion" : "Capilar-T90") {
        if case .failure = $0 { exportFailed = true }
        document = nil
      }.alert("No se pudo guardar el CSV",isPresented:$exportFailed) {
        Button("Cerrar", role:.cancel) {}
      }
  }

  private var video: some View {
    VStack(alignment: .leading,spacing: 10) {
      Text("Zona analizada").font(.headline)
      GeometryReader { geo in
        let h = min(geo.size.height, geo.size.width/reading.aspect)
        let w = h * reading.aspect
        ZStack {
          Color.black
          VideoSurface(player:player).frame(width:w,height:h)
          if let box = m.box(at:position) {
            Circle().stroke(.black.opacity(0.45),lineWidth:4)
              .overlay(Circle().stroke(Palette.jade,lineWidth:2))
              .frame(width: max(4,w * box.width), height: max(4,h * box.height))
              .offset(x: (box.midX-0.5)*w, y: (box.midY-0.5)*h)
          }
        }.clipShape(RoundedRectangle(cornerRadius:13))
      }.frame(height: 258).accessibilityLabel("Video con el círculo sobre el pulpejo seguido")
      HStack {
        Button {
          if playing { pause() } else {
            if position > reading.length-0.06 { seek(0) }
            playing = true
            player.play()
          }
        } label: { Image(systemName:playing ? "pause.fill":"play.fill").frame(width:40,height:44) }
          .accessibilityLabel(playing ? "Pausar":"Reproducir")
        Slider(value: Binding(get:{position},set:seek), in:0...reading.length)
          .accessibilityLabel("Posición en el video")
        Text(PhoneReading.format(position)+" s").font(.caption.monospacedDigit())
      }
      HStack {
        mark("Retirada", m.clockStart)
        mark("Pulpejo", m.release)
        if let point = reading.seconds { mark("T90",m.clockStart+point) }
      }
      Text("Comprueba que el círculo siga el dedo presionado. Solo se dibuja cuando el pulpejo queda visible.")
        .font(.footnote).foregroundStyle(Palette.muted)
    }.padding(15).background(.white,in:RoundedRectangle(cornerRadius:18))
  }

  private func mark(_ title: String,_ t: Double) -> some View {
    Button { seek(t) } label: {
      Text(title).font(.subheadline.weight(.semibold)).frame(maxWidth:.infinity,minHeight:44)
        .background(Palette.mist,in:RoundedRectangle(cornerRadius:12))
    }
  }

  private func pause() { playing = false; player.pause() }
  private func seek(_ t: Double) {
    pause()
    position = min(reading.length,max(0,t))
    player.seek(to: reading.videoTime(position), toleranceBefore:.zero,toleranceAfter:.zero)
  }
  private func open() {
    guard observer == nil else { return }
    player.isMuted = true
    player.replaceCurrentItem(with: AVPlayerItem(url: movie.url))
    seek(m.release)
    observer = player.addPeriodicTimeObserver(forInterval: CMTime(value:1,timescale:30),queue:.main) { t in
      guard playing, t.seconds.isFinite else { return }
      position = max(0,min(reading.length,t.seconds - reading.offset))
      if position >= reading.length - 0.001 || player.currentItem?.status == .failed { pause() }
    }
  }
  private func stop() {
    pause()
    if let observer { player.removeTimeObserver(observer); self.observer = nil }
    player.replaceCurrentItem(with:nil)
  }
}
#endif

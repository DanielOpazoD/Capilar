import AVKit
import SwiftUI
import UniformTypeIdentifiers

private let navy = Color(red: 0.055, green: 0.15, blue: 0.20)
private let ink = Color(red: 0.15, green: 0.24, blue: 0.30)
private let mute = Color(red: 0.32, green: 0.41, blue: 0.46)
private let teal = Color(red: 0.0, green: 0.42, blue: 0.39)
private let mint = Color(red: 0.28, green: 0.91, blue: 0.77)
private let paper = Color(red: 0.953, green: 0.965, blue: 0.967)
private func fmt(_ n: Double) -> String {
  String(format: "%.2f", n).replacingOccurrences(of: ".", with: ",")
}

private extension PointLimit {
  var label:String {
    switch self {
    case .duration: return "Falta tiempo tras la retirada"
    case .plateau: return "El color final aún no se estabiliza"
    case .rest: return "El color final difiere del reposo"
    case .fit: return "El ajuste de la curva es incierto"
    case .disagreement: return "El cruce y el ajuste dan tiempos distintos"
    case .variability: return "El cruce varía al repetir el cálculo"
    case .alternative: return "Se necesitó una segunda referencia final"
    case .repeated: return "Se repiten valores de color cerca del cruce"
    case .spatial: return "El contraste varía entre zonas"
    case .growing: return "El ajuste aumenta al incluir más vídeo"
    case .optical: return "Varía la luz en la piel vecina"
    case .missingReview: return "Falta una comprobación de la señal"
    case .axis: return "El eje solo se distingue por contraste local"
    case .spectrum: return "Se necesitó verificar el reflejo en cuatro zonas"
    case .exposureSupport: return "Se necesitó compensar la exposición"
    case .possibleGlare: return "Posible reflejo en varias zonas. Repite con luz difusa."
    case .gradual: return "La retirada prolongó la oclusión"
    }
  }
}

@MainActor final class Study: ObservableObject {
  @Published var finger = true
  @Published var lightLevel = ReflectionLevel.pulp
  var pad: Bool {finger && lightLevel == .pulp}
  @Published var blind = false
  @Published var selecting = false
  @Published var customStart = false
  @Published var revealed = false
  @Published var review = Review()
  @Published var hint: Withdrawal?
  @Published var anatomyReview: PadMap?
  @Published var findingFingers = false
  private var mapTask: Task<Void,Never>?
  private func resetMap() {
    mapTask?.cancel()
    mapTask=nil
    anatomyReview=nil
    findingFingers=false
  }
  // No se envían fotogramas a terceros. La ayuda anatómica se inicia
  // después de una abstención y no puede elegir el dedo ni iniciar el reloj.
  private func previewFingers(_ video:Clip,_ source:URL,_ id:UUID) {
    guard pad, !hiding, video.time.last!<=40 else {return}
    findingFingers=true
    mapTask=Task {
      let job=Task.detached(priority:.utility) {try? PadMap.scan(source,clip:video)}
      let map=await withTaskCancellationHandler(operation:{await job.value},onCancel:{job.cancel()})
      guard generation==id,!Task.isCancelled else {return}
      findingFingers=false
      guard pad,!hiding,result==nil,let map,let sample=map.reference else {return}
      anatomyReview=map
      if !playing && position<video.step {seek(sample.time)}
    }
  }
  var hiding: Bool { blind && !revealed }
  private var calculation: Task<Void, Never>?
  private var generation = UUID()
  @Published var url: URL?
  @Published var clip: Clip?
  @Published var result: Measurement?
  @Published var progress: Double?
  @Published var error: String?
  @Published var focus: CGPoint?
  @Published var position = 0.0
  @Published var playing = false
  @Published var message: String?
  let player = AVPlayer()
  var observer: Any?
  private var worker: Task<Void, Never>?
  private var ticket = UUID()
  var sample: Bool {
    ["Patron", "Contacto", "Una", "Pulpejo"].contains {
      url == Bundle.main.url(forResource: $0, withExtension: "mp4")
    }
  }
  func demo() {
    let example = pad ? "Pulpejo" : finger ? (lightLevel == .anatomy ? "Una" : "Contacto") : "Patron"
    if let file = Bundle.main.url(forResource: example, withExtension: "mp4")
    {
      load(file)
    }
  }
  init() {
    player.isMuted = true
    observer = player.addPeriodicTimeObserver(
      forInterval: CMTime(seconds: 0.05, preferredTimescale: 600), queue: .main
    ) { [weak self] time in
      Task { @MainActor in
        guard let self, let clip = self.clip else { return }
        self.position = max(0, min(clip.time.last!, time.seconds - clip.offset))
        self.playing = self.player.rate > 0
      }
    }
  }
  func clear() {
    worker?.cancel()
    selecting = false
    customStart = false
    calculation?.cancel()
    generation = UUID()
    revealed = false
    review = Review()
    hint = nil
    resetMap()
    ticket = UUID()
    player.pause()
    player.replaceCurrentItem(with: nil)
    url = nil
    clip = nil
    result = nil
    error = nil
    progress = nil
    focus = nil
    position = 0
    playing = false
  }
  func open() {
    let panel = NSOpenPanel()
    panel.allowedContentTypes = [.movie, .video, .mpeg4Movie, .quickTimeMovie]
    panel.allowsMultipleSelection = false
    if panel.runModal() == .OK, let file = panel.url { load(file) }
  }
  func load(_ file: URL) {
    guard file.isFileURL else { return }
    clear()
    let id = ticket
    let preparingPulp = pad
    url = file
    progress = 0
    worker = Task.detached(priority: .userInitiated) { [weak self] in
      do {
        let clip = try Reader.read(file, preparingPulp: preparingPulp) { p in
          Task { @MainActor [weak self] in
            if self?.ticket == id && self?.progress != nil { self?.progress = p }
          }
        }
        if Task.isCancelled { return }
        await self?.process(clip, id: id)
      } catch {
        await self?.fail(error.localizedDescription, id: id)
      }
    }
  }
  func fail(_ reason: String, id: UUID) {
    guard ticket == id else { return }
    error = reason
    progress = nil
    result = nil
  }
  func process(_ video: Clip, id: UUID) {
    guard id == ticket, let url else { return }
    clip = video
    player.replaceCurrentItem(with: AVPlayerItem(url: url))
    if hiding {
      progress = nil
      seek(0)
    } else {
      calculate(nil)
    }
  }
  func mark(_ start: Bool) {
    guard let clip, hiding else { return }
    let second = clip.time.min(by: { abs($0 - position) < abs($1 - position) })!
    if start { review.visible = second } else { review.returned = second }
    seek(second)
  }
  func finishReview() {
    guard hiding, review.ready else { return }
    revealed = true
    calculate(nil)
  }
  func exportReview() {
    guard let url, blind, revealed else { return }
    let panel = NSSavePanel()
    panel.allowedContentTypes = [.commaSeparatedText]
    panel.nameFieldStringValue = "Lectura-\(UUID().uuidString.prefix(8)).csv"
    guard panel.runModal() == .OK, let file = panel.url else { return }
    let record = review
    let isSample = sample
    let value = result
    let indication = hint
    let level = lightLevel.rawValue
    Task {
      do {
        let key = try await Task.detached { try Review.fingerprint(url) }.value
        let text = record.row(
          key: key, simulation: isSample, model: value, hint: indication, lightCheck: level)
        try text.write(to: file, atomically: true, encoding: .utf8)
      } catch { message = error.localizedDescription }
    }
  }
  func calculate(_ point: CGPoint?, trackFrom: Double? = nil) {
    guard let clip, let url, !hiding, !(blind && point != nil) else { return }
    // Un cambio a General o Contacto requiere sus propias rejillas.
    if !pad && clip.traces.isEmpty { load(url); return }
    selecting = false
    customStart = trackFrom != nil
    calculation?.cancel()
    generation = UUID()
    let current = generation
    let mode = finger
    let selectedLight: ReflectionLevel = point != nil && (lightLevel == .consensus || lightLevel == .anatomy) ? .maximum : lightLevel
    focus = point
    result = nil
    hint = nil
    resetMap()
    error = nil
    player.pause()
    playing = false
    progress = 0.96
    calculation = Task {
      let job = Task.detached(priority: .userInitiated) { () throws -> Measurement in
        let engine = try Decision.engine()
        if mode {
          return try Decision.run(
            clip, url: url, engine: engine, point: point, trackFrom: trackFrom, level: selectedLight
          )
        }
        return try engine.analyze(clip, point: point)
      }
      do {
        let value = try await withTaskCancellationHandler(
          operation: { try await job.value }, onCancel: { job.cancel() })
        guard current == generation else { return }
        self.result = value
        seek(value.release)
      } catch {
        guard current == generation else { return }
        self.error = error.localizedDescription
        if let h = error as? Withdrawal {
          self.error = h.localizedDescription
          self.hint = h
          seek(h.time)
        } else if selectedLight == .pulp, let p=error as? Problem,
          p.message.hasPrefix("Falta una punta") || p.message.hasPrefix("Hay varias orientaciones") {
          previewFingers(clip,url,current)
        }
      }
      progress = nil
    }
  }
  func seek(_ second: Double) {
    guard let clip else { return }
    player.pause()
    playing = false
    position = max(0, min(second, clip.time.last!))
    player.seek(
      to: CMTime(seconds: position + clip.offset, preferredTimescale: 60000),
      toleranceBefore: .zero, toleranceAfter: .zero)
  }
  func step(_ forward: Bool) {
    guard let t = clip?.time else { return }
    seek(
      forward
        ? (t.first { $0 > position + 0.004 } ?? t.last!) : (t.last { $0 < position - 0.004 } ?? 0))
  }
  func play() {
    guard let clip else { return }
    if player.rate > 0 {
      player.pause()
      playing = false
    } else {
      if position >= clip.time.last! - 0.07 { seek(0) }
      player.play()
      playing = true
    }
  }
  func export() {
    guard let m = result else { return }
    let panel = NSSavePanel()
    panel.allowedContentTypes = [.commaSeparatedText]
    panel.nameFieldStringValue = "Capilar-T90.csv"
    guard panel.runModal() == .OK, let file = panel.url else { return }
    do {
      let mode = customStart ? "asistido_zona_e_inicio" : (focus == nil ? "automatico" : "asistido")
      let rows = m.export14().split(separator: "\n").enumerated().map { i, line in
        String(line) + (i == 0 ? ",modo,patron_sintetico" : ",\(mode),\(sample ? 1 : 0)")
      }
      try (rows.joined(separator: "\n") + "\n").write(to: file, atomically: true, encoding: .utf8)
    } catch { message = error.localizedDescription }
  }
}
final class SilentPlayer: AVPlayerView {
  override func hitTest(_ point: NSPoint) -> NSView? { nil }
}
struct Playback: NSViewRepresentable {
  let player: AVPlayer
  func makeNSView(context: Context) -> AVPlayerView {
    let v = SilentPlayer()
    v.controlsStyle = .none
    v.player = player
    v.videoGravity = .resizeAspect
    return v
  }
  func updateNSView(_ view: AVPlayerView, context: Context) { view.player = player }
}
private struct Action: ButtonStyle {
  var primary = false
  func makeBody(configuration: Configuration) -> some View {
    configuration.label.font(.system(size: 14, weight: .semibold)).padding(.horizontal, 16).frame(
      height: 38
    )
    .foregroundStyle(primary ? Color.white : teal)
    .background(primary ? teal : teal.opacity(0.085), in: RoundedRectangle(cornerRadius: 9))
    .opacity(configuration.isPressed ? 0.65 : 1)
  }
}
// El intervalo entre las cuatro señales deja ver dónde difieren las zonas.
// Solo se dibuja donde hay muestras reales del pulpejo despejado.
struct ZoneBand: View {
  let m:Measurement
  let duration:Double
  let x:(Double)->Double
  let y:(Double)->Double
  var body: some View {
    Path { path in
      guard let detail=m.pulp,let range=m.shot else {return}
      var lower=[CGPoint]()
      for j in m.c.start..<range.upperBound {
        let sec=m.t[j]-m.clockStart
        if sec>duration {break}
        let values=detail.quadrants.map {100*(1-$0[j-range.lowerBound])}
        let pt=CGPoint(x:x(sec),y:y(values.max() ?? 0))
        lower.append(CGPoint(x:x(sec),y:y(values.min() ?? 0)))
        if j==m.c.start {path.move(to:pt)} else {path.addLine(to:pt)}
      }
      for pt in lower.reversed() {path.addLine(to:pt)}
      path.closeSubpath()
    }
    .fill(Color.blue.opacity(0.21))
    .allowsHitTesting(false)
    .accessibilityHidden(true)
  }
}
struct Curve: View {
  let m: Measurement
  let cursor: Double
  let pick: (Double) -> Void
  var body: some View {
    VStack(alignment: .leading, spacing: 12) {
      HStack {
        Text(
          m.pulp != nil ? "Recuperación del pulpejo" : m.path != nil
            ? "Curva con seguimiento"
            : m.contact ? "Recuperación ajustada" : "Recuperación del color"
        ).font(
          .system(size: 16, weight: .semibold))
        Spacer()
        Text(m.pulp != nil ? "Azul · 4 zonas    Ámbar · intervalo (s)" : m.contact ? "Desde la reaparición · segundos" : "Desde la liberación · segundos")
          .foregroundStyle(mute)
      }
      GeometryReader { geo in
        let w = geo.size.width - 62
        let h = geo.size.height - 28
        let duration = m.pulp != nil ? m.t.last! - m.clockStart : min(m.t.last! - m.clockStart, m.clockDuration * 1.32 + 0.3)
        let x: (Double) -> Double = { 40 + w * $0 / duration }
        let y: (Double) -> Double = { h * (1.1 - max(-0.08, min(1.1, $0 / 100))) / 1.18 }
        ZStack(alignment: .topLeading) {
          if let q=m.quality {
            let left=x(q.crossing.lower)
            let right=x(min(duration,q.crossing.upper))
            Rectangle().fill(Color.orange.opacity(0.15)).frame(width:max(0,right-left),height:h)
              .offset(x:left)
            if let t=q.stableFrom {
              Rectangle().fill(teal.opacity(0.09)).frame(width:max(0,x(duration)-x(t)),height:h)
                .offset(x:x(t))
              Rectangle().fill(teal.opacity(0.65)).frame(width:1,height:h).offset(x:x(t))
            }
          }
          if m.pulp != nil, m.release > m.clockStart {
            let ww = max(0,x(m.release-m.clockStart)-40)
            Rectangle().fill(mute.opacity(0.10)).frame(width:ww,height:h).offset(x:40)
          }
          ForEach([0, 50, 90], id: \.self) { v in
            let height = y(Double(v))
            Text("\(v) %").font(.caption).foregroundStyle(mute).position(x: 16, y: height)
            Path { p in
              p.move(to: .init(x: 40, y: height))
              p.addLine(to: .init(x: w + 40, y: height))
            }
            .stroke(
              v == 90 ? teal.opacity(0.68) : mute.opacity(0.19),
              style: .init(lineWidth: 1, dash: v == 90 ? [4, 4] : []))
          }
          ForEach(0...4, id: \.self) { tick in
            let sec = Double(tick) * duration / 4
            Text(fmt(sec)).font(.caption.monospacedDigit()).foregroundStyle(mute).position(
              x: x(sec), y: h + 15)
          }
          if m.pulp != nil {
            ZoneBand(m:m,duration:duration,x:x,y:y)
          }
          Path { p in
            for i in m.c.start..<m.t.count {
              let sec = m.t[i] - m.clockStart
              if sec > duration || m.shot?.contains(i) == false { break }
              let pt = CGPoint(x: x(sec), y: y(m.percent(i)))
              if i == m.c.start { p.move(to: pt) } else { p.addLine(to: pt) }
            }
          }.stroke(teal, style: .init(lineWidth: 2.7, lineJoin: .round))
          Rectangle().fill(teal.opacity(0.4)).frame(width: 1, height: h).offset(x: x(m.clockDuration))
          Circle().fill(teal).frame(width: 10, height: 10).position(
            x: x(m.clockDuration), y: y(m.pulp != nil ? 90 : m.percent(m.c.end)))
          if cursor >= m.clockStart && cursor <= m.clockStart + duration {
            Rectangle().fill(Color.orange).frame(width: 1.5, height: h).offset(
              x: x(cursor - m.clockStart))
          }
        }.contentShape(Rectangle()).gesture(
          DragGesture(minimumDistance: 0).onChanged { v in
            pick(m.clockStart + max(0, min(1, (v.location.x - 40) / w)) * duration)
          })
      }
    }.padding(20).background(.white, in: RoundedRectangle(cornerRadius: 16))
  }
}
struct Content: View {
  @ObservedObject var s: Study
  @State var showBare = true
  @State var hover = false
  @State var guide = false
  @State var comparing = false
  var header: some View {
    HStack(spacing: 11) {
      Image(systemName: "waveform.path.ecg.rectangle.fill").font(.system(size: 31)).foregroundStyle(
        teal)
      Text("Capilar 2.1.16").font(.system(size: 23, weight: .bold, design: .rounded))
      Divider().frame(height: 19).padding(.horizontal, 4)
      Picker("Modo", selection: $s.finger) {
        Text("Dedo sobre dedo").tag(true)
        Text("General").tag(false)
      }.pickerStyle(.segmented).labelsHidden().frame(width: 245)
        .disabled(s.progress != nil || (s.blind && s.url != nil)).onChange(of: s.finger) { _, _ in
          if !s.finger { s.blind = false }
          if s.sample { s.demo() } else { s.calculate(nil) }
        }
      Spacer()
      Button {
        guide = true
      } label: {
        Label("Cómo grabar", systemImage: "questionmark.circle")
      }.buttonStyle(.plain).foregroundStyle(teal)
      if s.url != nil {
        Button {
          s.open()
        } label: {
          Label("Otro video", systemImage: "folder")
        }.buttonStyle(Action())
        Button {
          s.clear()
        } label: {
          Image(systemName: "xmark.circle").font(.title3)
        }.buttonStyle(.plain).help("Cerrar el video")
      }
    }.padding(.bottom, 4)
  }
  var home: some View {
    VStack(spacing: 20) {
      Spacer()
      ZStack {
        Circle().fill(teal.opacity(0.09)).frame(width: 88, height: 88)
        Image(systemName: "video.badge.plus").font(.system(size: 38, weight: .medium))
          .foregroundStyle(teal)
      }
      VStack(spacing: 9) {
        Text("Tiempo de relleno capilar").font(.system(size: 30, weight: .semibold))
        Text(
          s.pad ? "Muestra la huella y el pliegue. Graba 1–2 s de reposo y al menos 10 s tras soltar." : s.finger
            ? "Arrastra un video del dedo en reposo, la presión del operador y la retirada."
            : "Arrastra una toma fija con reposo, compresión y retorno del color."
        ).font(.system(size: 16))
          .foregroundStyle(mute)
      }
      HStack(spacing: 12) {
        Button {
          s.open()
        } label: {
          Label("Elegir video", systemImage: "folder")
        }.buttonStyle(Action(primary: true))
        Button {
          s.demo()
        } label: {
          Label(s.pad ? "Simular el pulpejo" : s.finger && s.lightLevel == .anatomy ? "Simular presión sobre la uña" : "Probar con simulación", systemImage: "play.circle")
        }.buttonStyle(Action())
      }
      if s.finger {
        VStack(spacing: 7) {
          Picker("Método de análisis", selection: $s.lightLevel) {
            Text("Pulpejo").tag(ReflectionLevel.pulp)
            Text("Equilibrado").tag(ReflectionLevel.balanced)
            Text("Estricto").tag(ReflectionLevel.strict)
            Text("Máximo").tag(ReflectionLevel.maximum)
            Text("Consenso").tag(ReflectionLevel.consensus)
            Text("Anatomía").tag(ReflectionLevel.anatomy)
            Text("Espacial").tag(ReflectionLevel.spatial)
          }.pickerStyle(.segmented).frame(width: 740)
          Text(s.lightLevel.guidance).font(.callout).foregroundStyle(mute)
        }
        Toggle("Lectura ciega antes de mostrar el cálculo", isOn: $s.blind)
          .toggleStyle(.checkbox).foregroundStyle(ink)
      }
      Text(s.pad ? "MOV o MP4   ·   Hasta 40 s   ·   15 fps o más" : "MOV o MP4   ·   Hasta 90 s   ·   Velocidad original").font(.callout).foregroundStyle(
        mute)
      Spacer()
    }.frame(maxWidth: .infinity, maxHeight: .infinity).background(
      .white, in: RoundedRectangle(cornerRadius: 20)
    )
    .overlay(
      RoundedRectangle(cornerRadius: 20).strokeBorder(
        teal.opacity(0.32), style: .init(lineWidth: 1.5, dash: [7, 6])))
  }
  var helpView: some View {
    VStack(alignment: .leading, spacing: 18) {
      Text("Una maniobra por video").font(.title.bold())
      ForEach(
        Array(
          [
            "Pulpejo analiza la cara de la huella. Puedes grabar en horizontal o vertical. Muestra la punta y el primer pliegue con los dedos separados. Usa un fondo liso que contraste con la piel.",
            "Deja el pulpejo descubierto 1–2 s antes de la presión de tu protocolo. El operador puede llevar guante. Usa luz difusa y, si puedes, fija la exposición y el balance de blancos.",
            "Tras soltar, graba al menos 10 s sin mover el dedo ni la cámara. Si a los 5 s sigue pálido, graba al menos 15 s tras soltar. Máximo total de 40 s. Parar pronto puede acortar el T90.",
            "El reloj empieza al detectar la retirada y termina al 90 % del cambio de color. El inicio del movimiento puede diferir del cese de presión. Gris indica el tramo hasta el pico, azul las cuatro zonas, ámbar el intervalo técnico y el fondo verde la meseta observada.",
            "El círculo verde sigue el pulpejo y el azul controla la luz. Descarta la lectura si cambia el sitio. Usa el archivo original de la cámara. Al comprimirlo se pueden repetir colores y alterar el tiempo. En Motores puedes revisar el cruce.",
            "En lectura ciega marca el pulpejo, el inicio de la retirada y el retorno visual antes de comparar. Los métodos anteriores conservan su propio inicio de medición.",
          ].enumerated()), id: \.offset
      ) { i, v in
        HStack(alignment: .top, spacing: 14) {
          Text("\(i+1)").bold().foregroundStyle(teal)
          Text(v).fixedSize(horizontal: false, vertical: true)
        }
      }
      Divider()
      Text(
        "En Anatomía se sigue una uña en los rescates. General usa el canal verde. Los demás métodos pueden medir otros tejidos. Ningún modo mide la fuerza ni está validado para decisiones clínicas."
      ).foregroundStyle(mute).fixedSize(horizontal: false, vertical: true)
      HStack {
        Spacer()
        Button("Entendido") { guide = false }.buttonStyle(Action(primary: true)).keyboardShortcut(
          .defaultAction)
      }
    }.font(.system(size: 15)).lineSpacing(3).padding(30).frame(width: 490)
  }
  func viewer(_ clip: Clip) -> some View {
    VStack(spacing: 10) {
      GeometryReader { geo in
        let w = min(geo.size.width, geo.size.height * clip.aspect)
        let h = w / clip.aspect
        ZStack {
          navy
          ZStack(alignment: .topLeading) {
            Playback(player: s.player).allowsHitTesting(false)
            if s.pad,!s.hiding,!s.selecting,s.result==nil,
               let frame=s.anatomyReview?.near(s.position) {
              Path { path in
                for patch in frame.regions {
                  for (i,p) in patch.polygon.enumerated() {
                    let point=CGPoint(x:p.x*w,y:p.y*h)
                    if i==0 { path.move(to:point) } else { path.addLine(to:point) }
                  }
                  path.closeSubpath()
                }
              }.stroke(Color.orange,style:StrokeStyle(lineWidth:2,lineJoin:.round,dash:[5,3]))
              .shadow(color:.black,radius:1).allowsHitTesting(false)
            }
            if !s.hiding, !s.selecting, let nail = s.result?.nail ?? s.hint?.nail {
              let points = nail.contour(at: s.position)
              Path { path in
                for (i, p) in points.enumerated() {
                  let point = CGPoint(x: p.x*w, y: p.y*h)
                  if i == 0 { path.move(to: point) } else { path.addLine(to: point) }
                }
                if !points.isEmpty { path.closeSubpath() }
              }
              .stroke(Color.cyan, style: StrokeStyle(lineWidth: 2, lineJoin: .round, dash: [5,3]))
              .shadow(color: .black, radius: 1).allowsHitTesting(false)
            }
            if let m=s.result, let detail=m.pulp,let span=m.shot, !s.hiding, !s.selecting,
               m.box(at:s.position) != nil,let k=span.min(by:{abs(m.t[$0]-s.position)<abs(m.t[$1]-s.position)}) {
              let a=detail.control[k-span.lowerBound]
              Ellipse().stroke(.cyan, style:StrokeStyle(lineWidth:2,dash:[4,3]))
                .frame(width:a.width*w,height:a.height*h).offset(x:a.minX*w,y:a.minY*h)
            }
            if let r = s.result?.box(at: s.position), !s.selecting, !s.hiding {
              RoundedRectangle(cornerRadius:s.pad ? 200:4).stroke(mint, lineWidth: 2.5).shadow(
                color: .black, radius: 1
              )
              .frame(width: r.width * w, height: r.height * h).offset(x: r.minX * w, y: r.minY * h)
            } else if let r = s.hint?.rect, !s.hiding, !s.selecting {
              RoundedRectangle(cornerRadius: 3).stroke(
                .orange, style: StrokeStyle(lineWidth: 2.5, dash: [4, 3])
              )
              .frame(width: r.width * w, height: r.height * h).offset(x: r.minX * w, y: r.minY * h)
            } else if let f = s.focus, s.result == nil {
              Image(systemName: "scope").font(.title2).foregroundStyle(mint).position(
                x: w * f.x, y: h * f.y)
            }
            if s.blind, let p = s.review.point {
              Image(systemName: "scope").font(.title).foregroundStyle(.orange).position(
                x: w * p.x, y: h * p.y)
            }
            Color.clear.contentShape(Rectangle()).onTapGesture { pt in
              let mark = CGPoint(x: pt.x / w, y: pt.y / h)
              if s.hiding {
                s.review.point = mark
              } else if !s.blind && !s.pad {
                s.calculate(mark, trackFrom: s.selecting ? s.position : nil)
              }
            }
          }.frame(width: w, height: h)
        }.clipShape(RoundedRectangle(cornerRadius: 13))
      }
      HStack(spacing: 12) {
        Button {
          s.play()
        } label: {
          Image(systemName: s.playing ? "pause.fill" : "play.fill").frame(width: 16)
        }.keyboardShortcut(.space, modifiers: []).help("Reproducir o pausar")
        Button {
          s.step(false)
        } label: {
          Image(systemName: "backward.frame.fill")
        }.help("Fotograma anterior")
        Button {
          s.step(true)
        } label: {
          Image(systemName: "forward.frame.fill")
        }.help("Fotograma siguiente")
        if !s.hiding, !s.selecting, let a = s.result?.nail ?? s.hint?.nail {
          Button {
            s.seek(a.anchor)
          } label: {
            Label("Ver uña", systemImage: "scope").foregroundStyle(teal).font(.callout.bold())
          }.help("Ir al cuadro usado para segmentar la uña a " + fmt(a.anchor) + " s")
        }
        Slider(value: Binding(get: { s.position }, set: { s.seek($0) }), in: 0...clip.time.last!)
          .controlSize(.small)
        Text("\(fmt(s.position)) / \(fmt(clip.time.last!)) s").font(.callout.monospacedDigit())
      }.buttonStyle(.plain).padding(.horizontal, 6)
    }
  }
  var annotate: some View {
    VStack(alignment: .leading, spacing: 14) {
      Label("Lectura ciega", systemImage: "eye.slash").font(.headline).foregroundStyle(mint)
      Text(
        "Pausa y avanza fotograma a fotograma. Marca el centro del tejido comprimido con un clic."
      ).fixedSize(horizontal: false, vertical: true)
      Label(
        s.review.point == nil ? "Falta marcar la zona" : "Zona marcada",
        systemImage: s.review.point == nil ? "scope" : "checkmark.circle"
      ).foregroundStyle(mint)
      ForEach([true, false], id: \.self) { initial in
        let value = initial ? s.review.visible : s.review.returned
        Button {
          s.mark(initial)
        } label: {
          HStack {
            Text(initial ? (s.pad ? "Inicio de retirada" : "Piel visible") : "Retorno visual")
            Spacer()
            Text(value.map { fmt($0) + " s" } ?? "Marcar").monospacedDigit()
          }.padding(8).background(.white.opacity(0.12), in: RoundedRectangle(cornerRadius: 7))
        }.buttonStyle(.plain)
      }
      if let d = s.review.duration {
        Text("Intervalo visual   " + fmt(d) + " s").font(.headline)
      } else if s.review.visible != nil && s.review.returned != nil && s.review.reason == "medible"
      {
        Text("Marca el retorno después del inicio.").foregroundStyle(.orange)
      }
      Picker("Lectura", selection: $s.review.reason) {
        Text("Medible").tag("medible")
        Text("Zona oculta").tag("oculta")
        Text("Movimiento").tag("movimiento")
        Text("Luz o reflejos").tag("luz")
        Text("Retorno incierto").tag("incierto")
        Text("Falta la maniobra").tag("ausente")
      }.labelsHidden().colorScheme(.dark)
      Spacer(minLength: 0)
      Text("Al comparar, la lectura queda fija.").font(.callout).foregroundStyle(
        .white.opacity(0.8))
      Button("Comparar con Capilar") { s.finishReview() }.buttonStyle(.borderedProminent).tint(teal)
        .controlSize(.large).disabled(!s.review.ready)
    }.padding(22).foregroundStyle(.white).frame(width: 307).frame(
      maxHeight: .infinity, alignment: .topLeading
    )
    .background(navy, in: RoundedRectangle(cornerRadius: 16))
  }
  var comparison: some View {
    HStack(spacing: 12) {
      Image(systemName: "person.crop.circle").font(.title2).foregroundStyle(teal)
      Text("Lectura visual").font(.headline)
      if let d = s.review.duration {
        Text(fmt(d) + " s").font(.headline.monospacedDigit())
        if s.result?.pulp != nil {
          Text("T90 experimental disponible en Motores").foregroundStyle(mute)
        } else if let m = s.result {
          Text("Diferencia del T90   " + fmt(m.clockDuration - d) + " s").foregroundStyle(mute)
        }
      } else {
        Text("No evaluable").foregroundStyle(mute)
      }
      Spacer()
      Button("Exportar par CSV") { s.exportReview() }.buttonStyle(Action())
    }.padding(.horizontal, 16).padding(.vertical, 7).background(
      .white, in: RoundedRectangle(cornerRadius: 12))
  }
  // Solo afecta a las instrucciones de captura. La decisión y el motivo
  // original del motor se conservan aunque el mensaje sea desconocido.
  static func captureHint(_ reason: String) -> (title: String, advice: String)? {
    if reason.contains("textura") {
      return ("Falta detalle", "Acerca la cámara sin zoom digital. Enfoca el borde de la uña y mantén esa zona visible al soltar.")
    }
    if reason.contains("silueta") || reason.contains("desplazamiento amplio") {
      return ("Cambió la posición", "Apoya ambas manos y la cámara. Levanta el dedo que presiona sin arrastrar el dedo examinado.")
    }
    if reason.contains("brillo") || reason.contains("lejos del") || reason.contains("iluminación") {
      return ("Revisar la luz", "Evita sombras y reflejos. Fija la exposición antes de grabar y deja una zona de referencia visible.")
    }
    if reason.contains("curvas") || reason.contains("entre zonas") || reason.contains("entre sí") {
      return ("Zonas en desacuerdo", "Conserva el encuadre unos segundos después del retorno. Comprueba que se vea el mismo tejido.")
    }
    return nil
  }
  private func interval(_ band:TimeBand) -> String {
    fmt(band.lower)+"–"+fmt(band.upper)+" s"
  }
  private func motorRow(_ title:String, _ detail:String, _ value:String, active:Bool) -> some View {
    HStack(spacing:10) {
      RoundedRectangle(cornerRadius:2).fill(active ? teal : mute.opacity(0.22)).frame(width:4,height:33)
      VStack(alignment:.leading,spacing:3) {
        Text(title).font(.system(size:13,weight:.semibold))
        Text(detail).foregroundStyle(mute).font(.system(size:11))
      }
      Spacer(minLength:4)
      Text(value).monospacedDigit().bold().foregroundStyle(active ? teal : ink)
    }.accessibilityElement(children:.combine)
  }

  private func curveCard(_ check:CurveEvidence) -> some View {
    let note:String
    switch check.status {
    case .support: note="El cruce coincide con los modelos que mejor predicen los bloques ocultos. Esta comprobación es experimental. Se conserva el intervalo."
    case .unstable: note="Los tiempos, el tramo oculto o el color final impiden confirmar el cruce. Se conserva el intervalo."
    case .optics: note="La luz, el reposo o las diferencias entre zonas limitan la comparación. Prueba con luz fija y el archivo original."
    case .unclear: note="Los modelos de cola prolongada no muestran una ventaja suficiente para respaldar el cruce."
    }
    return VStack(alignment:.leading,spacing:6) {
      Label("Forma de la recuperación",systemImage:"waveform.path.ecg").font(.headline)
      Text("Menor error en bloques · "+check.family).bold()
      Text("Error al predecir los bloques  "+fmt(100*check.rms)+" %")
      Text("Error al predecir el final  "+fmt(100*check.late)+" %")
      Text("Errores respecto a la amplitud del cambio de color.").font(.caption).foregroundStyle(mute)
      Text(note).font(.callout)
    }.frame(maxWidth:.infinity,alignment:.leading).fixedSize(horizontal:false,vertical:true)
      .padding(11).background(paper,in:RoundedRectangle(cornerRadius:10))
  }

  private func colorSummary(_ value:ColorEnvelope.Output, _ m:Measurement) -> some View {
    VStack(alignment:.leading,spacing:7) {
      if value.light {
        Label("Evolución del color · Posible reflejo fijo",systemImage:"sun.max").font(.headline)
        Text("El modelo detectó cambios a lo largo del video parecidos a los de un reflejo. Este aviso puede aparecer aunque ninguna zona lo indique por separado.")
      }
      if let lo=value.lo,let hi=value.hi {
        Text("Puede haber reflejos sin aviso. Un rango estrecho también puede dejar fuera el tiempo real.")
          .font(.callout.bold()).fixedSize(horizontal:false,vertical:true)
        DisclosureGroup {
          VStack(alignment:.leading,spacing:6) {
            Text(fmt(floor(100*lo)/100)+"–"+fmt(ceil(100*hi)/100)+" s")
              .font(.title3.monospacedDigit().weight(.semibold))
            Text("Estimación del error a partir de videos simulados. El T90 y su intervalo original se conservan.")
              .font(.callout)
            HStack {
              Button("Límite inferior") {comparing=false;s.seek(m.clockStart+lo)}
              if let end=m.t.last,m.clockStart+hi<=end {
                Button("Límite superior") {comparing=false;s.seek(m.clockStart+hi)}
              }
            }.buttonStyle(.plain).foregroundStyle(teal).bold()
          }.frame(maxWidth:.infinity,alignment:.leading).padding(.top,5)
        } label: {
          Text("Rango experimental").font(.headline)
        }.tint(teal)
      }
    }.fixedSize(horizontal:false,vertical:true).frame(maxWidth:.infinity,alignment:.leading)
      .padding(11).background(paper,in:RoundedRectangle(cornerRadius:10))
  }

  func comparisonDetails(_ q:RecoveryQuality) -> some View {
    let review=s.result?.motorReview
    let engine=review?.engine ?? MotorReview.Engine.none
    return VStack(alignment:.leading,spacing:11) {
      VStack(alignment:.leading,spacing:4) {
        Text("T90 desde la retirada").font(.system(size:19,weight:.bold,design:.rounded))
        Text("El reloj comienza al retirar el dedo. El cruce es el momento en que el color recorre el 90 % del camino desde la máxima palidez visible hasta el color final estimado.").font(.callout).foregroundStyle(mute)
      }
      if let d=review,d.lightConflict,let local=d.endpoint,let result=s.result {
        VStack(alignment:.leading,spacing:6) {
          Label("Posible retraso por la luz",systemImage:"sun.max").font(.headline)
          Text("El canal verde cruza antes y cambia el color de la piel vecina. Revisa ambos momentos y repite con exposición fija.")
          HStack {
            Button("Ver verde") {comparing=false;s.seek(result.clockStart+local.green)}
            Button("Ver cruce") {comparing=false;s.seek(result.end)}
          }.buttonStyle(.plain).foregroundStyle(teal).bold()
        }.padding(12).frame(maxWidth:.infinity,alignment:.leading)
          .fixedSize(horizontal:false,vertical:true).background(Color.orange.opacity(0.12),in:RoundedRectangle(cornerRadius:10))
      } else if let d=review,d.follow.state == .variable,q.reportPoint {
        VStack(alignment:.leading,spacing:5) {
          Label("Cambió la piel de control",systemImage:"sun.max").font(.headline)
          Text(d.follow.state.title)
          if q.restDifference == nil {
            Text("Falta una referencia de reposo. Antes de presionar, muestra el pulpejo descubierto durante 1 a 2 s.")
          }
        }.padding(12).frame(maxWidth:.infinity,alignment:.leading)
          .fixedSize(horizontal:false,vertical:true).background(Color.orange.opacity(0.12),in:RoundedRectangle(cornerRadius:10))
      } else if let d=review {
        VStack(alignment:.leading,spacing:5) {
          Text(engine == .none ? "Sin selección" : "Contraste · "+engine.title)
            .font(.headline).foregroundStyle(ink)
          Text(d.context == .confirmed ? "El cruce y el ajuste coinciden. La exactitud del tiempo sigue sin comprobarse." : d.context.message)
        }.padding(12).frame(maxWidth:.infinity,alignment:.leading)
          .background(engine == .none ? Color.orange.opacity(0.12) : teal.opacity(0.09),
                      in:RoundedRectangle(cornerRadius:10))
      }
      if let finger=q.identity {
        VStack(alignment:.leading,spacing:4) {
          Text("Seguimiento del pulpejo").font(.headline)
          Text(finger.linked ? "La posición coincide con la falange visible antes de la presión." :
                               "Se siguió la punta desde el final. Falta un enlace claro con el reposo.")
          if finger.neighbors>0 {
            Text("Dedos vecinos al final  "+String(finger.neighbors))
            if !finger.allChecked {Text("El vídeo no permite comprobar todos los dedos vecinos.")}
          }
        }.font(.callout).foregroundStyle(ink).fixedSize(horizontal:false,vertical:true)
      }
      if let votes=q.glareVotes {
        Text(q.glareWarning
          ? "Posible reflejo en \(votes) de 4 zonas. La luz puede imitar la recuperación. Repite con luz difusa."
          : "Control por zonas · \(votes) de 4 con patrón de reflejo")
          .font(.callout).foregroundStyle(q.glareWarning ? Color(red:0.60,green:0.27,blue:0.03) : mute)
          .fixedSize(horizontal:false,vertical:true)
      }
      if let accepted=s.result?.halfSecondCandidate {
        DisclosureGroup("Revisión experimental · 0,50 s") {
          VStack(alignment:.leading,spacing:6) {
            Text(accepted ? "T90 observado de "+fmt(q.crossing.value)+" s"
                          : "Esta revisión solo admite el intervalo de "+fmt(q.crossing.lower)+"–"+fmt(q.crossing.upper)+" s")
              .font(.headline.monospacedDigit())
            if s.result?.localConsensus == true {
              Text(LocalConsensus.explanation).font(.callout).fixedSize(horizontal:false,vertical:true)
            } else if let evidence = s.result?.crossingEvidence {
              Text(evidence.explanation).font(.callout).fixedSize(horizontal:false,vertical:true)
            }
            Text("Un reflejo puede simular una recuperación aunque las zonas coincidan. El objetivo de error inferior a 0,50 s se evaluó en simulaciones. Se desconoce el error de esta toma y se conserva el resultado principal.")
          }.frame(maxWidth:.infinity,alignment:.leading).padding(.top,6)
        }.tint(teal).fixedSize(horizontal:false,vertical:true).padding(11)
          .background(paper,in:RoundedRectangle(cornerRadius:10))
      }
      if let m=s.result,let support=m.pointSupport {
        VStack(alignment:.leading,spacing:6) {
          Label(q.reportPoint ? "Cifra con revisión adicional" : "Comprobación experimental",
                systemImage:"waveform.path.ecg").font(.headline)
          Text(support.reason=="color_repetido" ?
            "Algunos cuadros repiten el color. El modelo comparó la pausa con los cambios del verde y de las cuatro zonas." :
            "La curva ajustada y el cruce difieren. El modelo revisó el color de las cuatro zonas, la retirada y la estabilidad.")
          if !q.reportPoint {
            DisclosureGroup("Ver cruce de investigación") {
              Text(fmt(q.crossing.value)+" s · Se mantiene el intervalo como resultado principal.")
                .frame(maxWidth:.infinity,alignment:.leading)
            }.tint(teal)
          }
          Text("Entrenado con simulaciones. La precisión individual sigue sin comprobarse.").bold()
        }.fixedSize(horizontal:false,vertical:true).padding(11).background(paper,in:RoundedRectangle(cornerRadius:10))
      }
      if !q.reportPoint && !q.limitations.isEmpty {
        VStack(alignment:.leading,spacing:3) {
          Text("Por qué se muestra un intervalo").font(.headline)
          if let d=review,q.limitations.contains(.duration) {
            Text("Hay "+fmt(d.followUp)+" s desde la retirada. El análisis necesitaba al menos "+fmt(d.needed)+" s para comprobar el final.")
            Text("En la próxima toma graba 1–2 s antes de presionar y 10 s tras soltar. Si el color aún cambia a los 5 s, continúa hasta los 15 s.")
          }
          ForEach(q.limitations,id:\.rawValue) { limit in
            Text("• "+limit.label).font(.callout).fixedSize(horizontal:false,vertical:true)
          }
        }.foregroundStyle(ink)
      }
      motorRow("Cruce observado","Referencia principal",q.reportPoint ? fmt(q.crossing.value)+" s" :
          interval(q.crossing),active:engine == .crossing)
      if q.reportPoint {Text("Rango del cruce  "+interval(q.crossing)).foregroundStyle(mute)}
      if let m=s.result,let value=m.colorEstimate,value.light || value.lo != nil {
        colorSummary(value,m)
      }
      if let shape=review?.curve {curveCard(shape)}
      if q.reportPoint,!q.glareWarning,let updated=review?.refresh,let m=s.result {
        // Mostrar la diferencia de las dos cifras visibles. El CSV conserva
        // la diferencia calculada antes del redondeo.
        let shift=((updated.value*100).rounded()-(q.crossing.value*100).rounded())/100
        VStack(alignment:.leading,spacing:6) {
          HStack {
            Text("T90 entre cambios").font(.headline)
            Spacer()
            Text(fmt(updated.value)+" s").monospacedDigit().bold()
          }
          Text(shift==0 ? "Estimación experimental · Misma centésima" :
                 "Estimación experimental · "+fmt(abs(shift))+(shift<0 ? " s antes" : " s después"))
            .font(.callout).foregroundStyle(teal)
          Text("Se interpoló el color de píxeles repetidos en \(updated.zones) de 4 zonas. Una pausa real puede parecer una repetición.")
            .font(.caption).foregroundStyle(mute)
          HStack(spacing:16) {
            Button {comparing=false;s.seek(m.end)} label: {
              Label("Ver observado",systemImage:"play.circle")
            }
            Button {comparing=false;s.seek(m.clockStart+updated.value)} label: {
              Label("Ver estimación",systemImage:"play.circle")
            }
          }.buttonStyle(.plain).font(.callout.bold()).foregroundStyle(teal)
        }.padding(11).frame(maxWidth:.infinity,alignment:.leading)
          .fixedSize(horizontal:false,vertical:true)
          .background(paper,in:RoundedRectangle(cornerRadius:10))
      }
      if let f=q.fitted {
        motorRow("Asíntota libre","Estima el color final",interval(f),active:engine == .free)
      } else {
        motorRow("Asíntota libre","Estima el color final","Sin ajuste",active:false)
      }
      if let a=review?.anchor {
        motorRow("Meseta fija","Sensibilidad del cálculo",fmt(a.lower)+"–"+fmt(a.upper)+" s",
                 active:engine == .anchored)
      } else {
        motorRow("Meseta fija","Necesita un final estable","Sin ajuste",active:false)
      }
      Divider()
      if let d=review {
        VStack(alignment:.leading,spacing:5) {
          Text("Seguimiento tras soltar  "+fmt(d.followUp)+" s").bold()
          if d.followUp+q.frame<d.needed && d.context != .short {
            Text("También falta seguimiento. Graba 10–15 s tras soltar con el dedo y la cámara quietos.")
          }
          if d.follow.state == .variable {
            Text("Variación del control  "+fmt(100*d.follow.opticalRange)+" % de la amplitud del pulpejo.")
          }
        }
        VStack(alignment:.leading,spacing:5) {
          HStack {
            Image(systemName:"rectangle.stack")
            Text("Tramo final").bold()
            Spacer()
            Text(d.follow.state == .unstable ? "Revisar" :
                 d.follow.state == .consistent ? "Comparado" : "Sin comprobar")
              .font(.caption.bold())
          }
          Text(d.follow.state.title)
          if let spatial=d.spatial,spatial.sparse {
            Text("Las cuatro zonas repitieron su color respecto al cuadro previo durante el "+fmt(100*spatial.repeated)+" % de la segunda mitad del trayecto al cruce. La racha más larga duró "+fmt(spatial.longest)+" s.")
          }
          if d.spatial?.state == .uneven && d.context != .uneven && d.context != .sectorAgreement {
            Text("También se observó una diferencia de contraste entre zonas.")
          }
        }.padding(11).frame(maxWidth:.infinity,alignment:.leading)
         .background(paper,in:RoundedRectangle(cornerRadius:10))
        if let e=d.endpoint {
          VStack(alignment:.leading,spacing:5) {
            Label("Color cerca del 90 %",systemImage:"waveform.path").font(.headline)
            if d.localStatus == .conflict {
              Text("Discrepancia extrema. El color se repite y los canales se apartan del cruce. Comprueba el archivo original.").bold()
            } else if d.localStatus == .limited {
              Text("El control local no pudo confirmar el cruce. La compresión puede alterar el color.")
            } else {
              Text("El control local coincide con el cruce. Esto no garantiza la exactitud.")
            }
            Text("Mayor pausa de color  "+fmt(e.pause)+" s")
            Text("Cambios antes y desde el cruce  \(e.before) y \(e.after)")
            Text("Diferencia con el verde  "+fmt(abs(e.green-e.observed))+" s")
            Text("Diferencia con la luminosidad  "+fmt(abs(e.luma-e.observed))+" s")
            Text("Diferencia con el tramo inicial  "+fmt(abs(e.early-e.observed))+" s")
            Text("Las diferencias se miden respecto al cruce observado. Los canales comparten imagen y pueden equivocarse juntos.")
              .font(.caption).foregroundStyle(mute)
          }.fixedSize(horizontal:false,vertical:true).padding(11).frame(maxWidth:.infinity,alignment:.leading)
            .background(paper,in:RoundedRectangle(cornerRadius:10))
        }
        if let check=d.temporal {
          VStack(alignment:.leading,spacing:5) {
            Text("Cruce por bloques de tiempo").bold()
            Text(check.supported ? "Los bloques respaldan el cruce observado." :
              d.context == .endpointAgreement ? "Los bloques por sí solos no bastan. Se usó la comprobación local de color." :
              "Los cambios entre bloques superan el margen técnico.")
            Text("Mayor pausa de color  "+fmt(check.run)+" s")
            Text("Variación al quitar cuadros  "+fmt(check.sampling)+" s")
            Text("Variación entre zonas  "+fmt(check.sectors)+" s")
            Text("Variación en el canal verde  "+fmt(check.green)+" s")
            Text("Suma de control  "+fmt(check.total)+" s  ·  Margen  "+fmt(check.tolerance)+" s")
            Text("La suma incluye el muestreo y la diferencia con el ajuste. No es un intervalo de confianza.")
              .font(.caption)
          }.fixedSize(horizontal:false,vertical:true)
        }
        if let diff=d.disagreement {
          Text("Diferencia entre ajustes  "+fmt(diff)+" s")
        }
      }
      if let r=q.restDifference {
        Text("Diferencia con el reposo  "+fmt(100*abs(r))+" %")
      } else {Text("Sin reposo comparable antes de la presión.")}
      if let slope=q.slope {Text("Pendiente final  "+fmt(100*slope)+" %/s")}
      if let f=q.fitted,engine == .free {
        Text("Estimación experimental del ajuste libre  "+fmt(f.value)+" s")
      } else if let a=review?.anchor,engine == .anchored {
        Text("Estimación experimental con meseta fija  "+fmt(a.value)+" s")
      }
      Text("El CSV conserva los cálculos para revisión. Los rangos describen la sensibilidad del análisis y pueden excluir el tiempo real.")
        .font(.system(size:12)).foregroundStyle(mute)
    }.font(.system(size:13)).foregroundStyle(ink)
      .frame(width:345,alignment:.leading).fixedSize(horizontal:false,vertical:true)
      .padding(20).background(.white)
  }
  func info(_ clip: Clip) -> some View {
    VStack(alignment: .leading, spacing: s.result?.pulp != nil ? 7 : 10) {
      if let m=s.result,let detail=m.pulp,let span=m.shot,let q=m.quality {
        Text("Pulpejo · T90 desde la retirada").font(.headline).foregroundStyle(mint)
        Text(m.pulpWindow.title ?? (q.state == .changing ? "Meseta no alcanzada" :
             q.state == .uncertain ? "Meseta sin confirmar" :
             q.reportPoint ? "Meseta observada" : "Precisión limitada"))
          .font(.system(size:21,weight:.semibold,design:.rounded)).foregroundStyle(.yellow)
          .lineLimit(1).minimumScaleFactor(0.8)
        if q.glareWarning && m.colorEstimate?.light == true {
          Text("Ambos controles detectan un posible reflejo. La cifra puede ser falsa. Repite con luz difusa.")
            .font(.callout.bold()).foregroundStyle(.orange).fixedSize(horizontal:false,vertical:true)
        } else if q.glareWarning {
          Text("Posible reflejo. Repite con luz difusa.\nSolo para investigación.")
            .font(.callout.bold()).foregroundStyle(.orange).fixedSize(horizontal:false,vertical:true)
        } else if m.colorEstimate?.light == true {
          Text("Posible reflejo fijo. Revisa el color en Ver T90 y motores.")
            .font(.callout.bold()).foregroundStyle(.orange).fixedSize(horizontal:false,vertical:true)
        } else if let note = m.pulpWindow.note {
          Text(note).font(.callout).fixedSize(horizontal:false,vertical:true)
        } else if q.reportPoint && m.pointSupport != nil {
          Text("Cifra con revisión adicional en simulaciones. Revisa el intervalo y los motores.")
            .font(.callout).foregroundStyle(.yellow).fixedSize(horizontal:false,vertical:true)
        } else if m.motorReview?.lightConflict == true {
          Text("Posible retraso por la luz.\nFija la exposición y repite la toma.").font(.callout.bold())
            .foregroundStyle(.orange).fixedSize(horizontal:false,vertical:true)
        } else if q.reportPoint && m.motorReview?.follow.state == .variable {
          Text("Cambió la piel de control.\nRepite la toma con luz fija.").font(.callout.bold())
            .foregroundStyle(.orange).fixedSize(horizontal:false,vertical:true)
        } else if q.reportPoint && m.motorReview?.localStatus == .conflict {
          Text("Discrepancia extrema de color.\nSolo para investigación.")
            .font(.callout.bold()).foregroundStyle(.orange).fixedSize(horizontal:false,vertical:true)
        } else if q.reportPoint && m.motorReview?.localStatus == .limited {
          Text("Cruce sin confirmación local.\nRevisa el original. Solo investigación.")
            .font(.callout).foregroundStyle(.yellow).fixedSize(horizontal:false,vertical:true)
        } else {
          Text("El tiempo y su intervalo pueden ser imprecisos. Solo para investigación.")
            .font(.callout).fixedSize(horizontal:false,vertical:true)
        }
        Button {comparing.toggle()} label: {
          Label("Ver T90 y motores",systemImage:"waveform.path.ecg")
            .frame(maxWidth:.infinity)
        }.buttonStyle(.borderedProminent).tint(teal).controlSize(.large)
         .popover(isPresented:$comparing) {
           ViewThatFits(in:.vertical) {
             comparisonDetails(q)
             ScrollView {comparisonDetails(q)}
           }.frame(width:385).frame(maxHeight:610)
         }
        Divider().background(.white.opacity(0.35))
        Text("Posiciones en el vídeo · no son duraciones").font(.callout.bold()).foregroundStyle(mint)
        if let start=q.stableFrom {
          Button {s.seek(m.clockStart+start)} label: {
            HStack {
              Text("Color estable desde")
              Spacer()
              Text(fmt(m.clockStart+start)+" s").monospacedDigit()
              Image(systemName:"arrow.up.right.circle")
            }.foregroundStyle(mint)
          }.buttonStyle(.plain)
        }
        let moments=[m.clockStart,m.t[span.lowerBound],m.release,m.end]
        ForEach(0..<4,id: \.self) { i in
          Button {s.seek(moments[i])} label: {
            HStack {
              Text(["Inicio de retirada","Pulpejo despejado","Pico visible","Cruce observado (90 %)"][i])
              Spacer()
              Text(fmt(moments[i])+" s").monospacedDigit()
              Image(systemName:"arrow.up.right.circle").foregroundStyle(mint)
            }
          }.buttonStyle(.plain)
        }
        Divider().background(.white.opacity(0.35))
        Text("Verde · pulpejo     Azul · control").font(.callout.bold()).foregroundStyle(mint)
        Text((detail.chromatic ? "4 zonas · G/R y verde · " : "4 cuadrantes · dispersión ")+fmt(m.spread)+" s").font(.callout)
          .help("Mediana de las diferencias absolutas entre el cruce del 90 % de cada zona y el cruce conjunto. El retorno se interpola entre dos cuadros visibles.")
        Text((detail.flags.contains("rojo_al_limite") ? "Rojo al límite. " : "") +
          (q.reportPoint && m.motorReview?.localStatus == .conflict ? "El color se repite y los canales difieren. No interpretes la cifra sin revisar la grabación." :
           m.motorReview?.lightConflict == true ? "Revisa el verde y el cruce en Ver T90 y motores. Solo para investigación." :
           m.motorReview?.follow.state == .variable && q.reportPoint ? "Revisa la zona azul antes de interpretar la cifra. Solo para investigación." :
           m.motorReview?.context == .confirmed ? "El color se estabilizó. Comprueba que el círculo verde siga el mismo pulpejo." :
           m.motorReview?.context.message ?? "La retirada puede preceder al cese de presión."))
          .font(.callout).foregroundStyle(.white.opacity(0.86)).fixedSize(horizontal:false,vertical:true)
        Spacer(minLength:0)
        Button {s.export()} label: {
          Label("Exportar curva CSV",systemImage:"square.and.arrow.up").frame(maxWidth:.infinity)
        }.buttonStyle(.borderedProminent).tint(teal).controlSize(.large)
      } else if let m = s.result {
        if s.focus != nil {
          Text(s.customStart ? "Asistido · zona e inicio" : "Asistido · zona").font(.caption.bold())
            .foregroundStyle(.yellow)
        }
        let early = m.reference == "meseta_temprana_verificada"
        Text(
          m.path != nil
            ? (early ? "T90 visible · retorno rápido" : "T90 visible · " + (m.recoveredNail ? "uña" : "seguimiento"))
            : m.contact ? "T90 visible · experimental" : "Relleno estimado · T90"
        ).font(.headline)
          .foregroundStyle(m.path == nil ? mint : Color(red: 1, green: 0.79, blue: 0.48))
        Text(fmt(m.seconds) + " s").font(.system(size: 43, weight: .semibold, design: .rounded))
          .monospacedDigit()
        if let interval = m.fromMovement {
          HStack {
            Text("Desde el movimiento")
            Spacer()
            Text(fmt(interval) + " s").monospacedDigit().bold()
          }.foregroundStyle(.yellow).font(.callout)
        }
        if let calibrated = m.calibrated {
          HStack {
            if m.bare != nil {
              Button {
                showBare.toggle()
              } label: {
                HStack(spacing: 5) {
                  Text(showBare ? "IA · sin guante" : "IA · mixta")
                  Image(systemName: "arrow.left.arrow.right").font(.caption.bold())
                }.padding(.horizontal, 7).padding(.vertical, 3)
                  .background(mint.opacity(0.12), in: RoundedRectangle(cornerRadius: 6))
              }.buttonStyle(.plain).foregroundStyle(mint)
                .help("Cambiar entre el ajuste sin guante y el ajuste mixto")
            } else {
              Text("IA · mixta")
            }
            Spacer()
            Text(fmt(showBare ? (m.bare ?? calibrated) : calibrated) + " s").monospacedDigit()
              .bold()
          }.foregroundStyle(mint).font(.callout)
        }
        if let adjusted = m.curveTime {
          HStack {
            Text("IA · curva")
            Spacer()
            Text(fmt(adjusted) + " s").monospacedDigit().bold()
          }.foregroundStyle(mint).font(.callout)
            .help("Estimación adicional a partir de simulaciones. Se conserva el T90 visible.")
        }
        ForEach(m.movementIndex != nil ? [-1, 0, 1] : [0, 1], id: \.self) { i in
          let t = i == -1 ? m.t[m.movementIndex ?? m.c.start] : i == 0 ? m.release : m.end
          Button {
            s.seek(t)
          } label: {
            HStack {
              Text(
                i == -1
                  ? "Movimiento probable"
                  : i == 0
                    ? (m.recoveredNail ? "Pico visible en la uña" : (m.contact ? "Piel visible" : "Liberación estimada")) : "Retorno al 90 %")
              Spacer()
              Text(fmt(t) + " s").monospacedDigit()
              Image(systemName: "arrow.up.right.circle").foregroundStyle(mint)
            }
          }.buttonStyle(.plain)
        }
        Divider().background(.white.opacity(0.35))
        Text("\(m.zones) zonas · Dispersión de \(fmt(m.spread)) s").font(.callout)
        Text(
          m.recoveredNail
            ? "Uña seguida hacia atrás desde " + fmt(m.nail?.anchor ?? m.release) + " s. Revisa el inicio y la zona verde. El pico puede ser tardío."
            : m.nail != nil
            ? "Cálculo de Consenso. El contorno celeste indica la uña estimada y el recuadro verde la zona medida. Comprueba que coincidan."
            : m.lightCheck == "consenso_ampliado"
            ? "Lectura adicional por consenso. Revisa la zona y el retorno. Estimación experimental."
            : m.curveTime != nil
            ? "IA 1.8 es un ajuste simulado. Revisa los hitos en el video. La curva muestra el T90 visible."
            : m.calibrated != nil
            ? "La IA ajusta el intervalo desde el movimiento. Puede haber presión al mover el dedo. Descarta la cifra si hay reflejos."
            : m.movementIndex != nil
              ? "Ambos tiempos terminan al 90 %. El dedo puede moverse mientras aún presiona. Verifica los tres cuadros."
              : early
                ? "Se compararon dos ventanas de tiempo. Comprueba la zona y el inicio. El tiempo oculto bajo el dedo queda fuera."
                : m.path != nil
                  ? "Referencia posterior al contacto. La compresión del archivo puede alterar el resultado. Descártalo si el recuadro cambia de tejido."
                  : m.contact
                    ? "Puede haber relleno bajo el dedo. Descarta la cifra si el recuadro se aparta del sitio comprimido."
                    : "Comprueba el recuadro y ambos tiempos antes de exportar."
        ).foregroundStyle(
          .white.opacity(0.8)
        ).fixedSize(horizontal: false, vertical: true)
        Spacer(minLength: 0)
        Button {
          s.export()
        } label: {
          Label("Exportar curva CSV", systemImage: "square.and.arrow.up").frame(maxWidth: .infinity)
        }.buttonStyle(.borderedProminent).tint(teal).controlSize(.large)
      } else {
        let tip = s.finger && !s.pad && s.hint?.lightCheck == nil ? Self.captureHint(s.error ?? "") : nil
        Image(systemName: "waveform.slash").font(.title).foregroundStyle(mint)
        Text(
          s.hint?.lightCheck != nil
            ? (s.hint?.insufficientColor == true ? "Color incompleto" : "Posible reflejo")
            : s.pad && s.error?.hasPrefix("Posible destello local")==true ? "Posible destello"
            : s.pad && (s.error?.contains("otra retirada") == true || s.error?.contains("Dos dedos se destapan") == true) ? "Sin tiempo. Enfoca una sola retirada y mantén los dedos vecinos visibles y quietos."
            : s.pad && s.anatomyReview != nil ? "Dedos visibles" : tip?.title ?? "Sin estimación"
        ).font(.title2.bold())
        if let h = s.hint {
          Button("Revisar posible retirada a " + fmt(h.time) + " s") { s.seek(h.time) }.buttonStyle(
            .bordered
          ).tint(mint)
        }
        if s.pad && s.anatomyReview != nil {
          Text("Falta una retirada inequívoca sobre un único pulpejo.").fixedSize(horizontal:false,vertical:true)
        } else if s.pad && s.error?.hasPrefix("Posible destello local")==true {
          Text("El rojo y el azul acompañan al verde. No se pudo separar un reflejo del retorno del color.").fixedSize(horizontal:false,vertical:true)
        } else {
          Text(s.error ?? "").fixedSize(horizontal: false, vertical: true)
        }
        if s.pad,!s.hiding,s.findingFingers {
          HStack { ProgressView().controlSize(.small); Text("Buscando dedos visibles…") }.font(.callout)
        } else if s.pad,!s.hiding,let map=s.anatomyReview,let sample=map.reference {
          Text("El naranja marca puntas visibles en algunos fotogramas. Comprueba la cara palmar y qué dedo recibió presión.")
            .font(.callout).fixedSize(horizontal:false,vertical:true).foregroundStyle(.white.opacity(0.9))
          HStack {
            Button("Ver dedos") {s.seek(sample.time)}
            Button("Siguiente imagen") {
              let photo=map.photos.first{$0.time>s.position+map.tolerance} ?? map.photos[0]
              s.seek(photo.time)
            }
          }.buttonStyle(.bordered).tint(mint)
        }
        if let note = s.hint?.anatomyNote {
          Text("Seguimiento de uña · " + note).font(.callout).foregroundStyle(mint)
            .fixedSize(horizontal: false, vertical: true)
        }
        if s.hint?.nail != nil && s.hint?.anatomyNote == nil {
          Text("El contorno celeste permite revisar la uña. La señal no permite estimar el tiempo.").font(.callout).foregroundStyle(.white.opacity(0.9))
            .fixedSize(horizontal: false, vertical: true)
        } else if let tip, s.hint?.anatomyNote == nil {
          Text(tip.advice).font(.callout).foregroundStyle(.white.opacity(0.9)).fixedSize(horizontal: false, vertical: true)
        } else if s.finger && !s.pad && !s.blind && s.hint?.lightCheck == nil {
          Text(
            "Para revisar, pausa en el primer cuadro visible y usa Marcar inicio sobre el tejido."
          )
          .font(.callout)
          .foregroundStyle(.white.opacity(0.85)).fixedSize(horizontal: false, vertical: true)
        }
        Spacer()
        Text(
          s.pad && s.error?.hasPrefix("Posible destello local")==true ? "Sin tiempo. Repite con luz difusa, exposición fija y sin brillos sobre la piel."
            : s.pad && (s.error?.contains("otra retirada") == true || s.error?.contains("Dos dedos se destapan") == true) ? "Sin tiempo. Enfoca una sola retirada y mantén los dedos vecinos visibles y quietos."
            : s.pad && s.anatomyReview != nil ? "Sin tiempo. Separa los dedos y deja visible el primer pliegue."
            : s.pad ? "Sin tiempo. Muestra el pulpejo y el primer pliegue con los dedos separados. Usa un fondo liso que contraste con la piel." : s.hint?.lightCheck != nil
            ? "Sin tiempo estimado. La marca señala una posible retirada."
            : tip != nil ? "Sin tiempo estimado. Revisa la toma original."
            : s.blind
              ? "La lectura visual se conserva aunque el programa se abstenga."
              : "Haz clic en el tejido para revisar esa zona. Incluye el reposo inicial."
        )
        .foregroundStyle(mint).fixedSize(horizontal: false, vertical: true)
      }
    }.foregroundStyle(.white).padding(22).frame(width: 307).frame(
      maxHeight: .infinity, alignment: .topLeading
    ).background(navy, in: RoundedRectangle(cornerRadius: 16))
  }
  var body: some View {
    VStack(spacing: 16) {
      header
      if let file = s.url {
        HStack {
          Text(
            s.hiding
              ? "Lectura ciega · marca la zona y los tiempos"
              : s.sample ? (s.pad ? "Simulación · presión sobre el pulpejo" : file.lastPathComponent == "Una.mp4" ? "Simulación · T90 programado de 1,38 s" : "Simulación · T90 programado de 2,40 s") : file.lastPathComponent
          )
          .font(.headline).lineLimit(1).truncationMode(.middle)
          Spacer()
          if let clip = s.clip {
            Text("\(clip.time.count) muestras · \(fmt(clip.fps)) fps").foregroundStyle(mute)
            if s.finger && !s.blind && !s.pad {
              Button(s.selecting ? "Cancelar marca" : "Marcar inicio") {
                s.player.pause()
                s.playing = false
                s.selecting.toggle()
              }.buttonStyle(.link).help(
                "Pausa en la reaparición y haz clic en el tejido. Quedará registrado como asistido."
              )
            }
            if s.blind {
              Text(s.hiding ? "Pendiente" : "Lectura fijada").foregroundStyle(teal)
            } else if s.pad {
              Text("Pulpejo automático").foregroundStyle(teal)
            } else if s.focus != nil {
              Button("Volver al automático") { s.calculate(nil) }.buttonStyle(.link)
            } else {
              Button("Centrar zona") { s.calculate(.init(x: 0.5, y: 0.5)) }.buttonStyle(.link).help(
                "Repetir el análisis cerca del centro de la imagen")
            }
          }
        }
        if let p = s.progress {
          Spacer()
          ProgressView("Analizando el color del video…", value: p).frame(width: 290)
          Button("Cancelar") { s.clear() }.buttonStyle(Action())
          Spacer()
        } else if let clip = s.clip {
          HStack(alignment: .top, spacing: 18) {
            viewer(clip)
            if s.hiding { annotate } else { info(clip) }
          }.frame(minHeight: 326)
          if s.selecting {
            Text(
              "Pausa en la primera imagen de piel visible y haz clic en el centro de la zona comprimida."
            ).font(.headline).foregroundStyle(teal)
          }
          if s.blind && s.revealed { comparison }
          if let m = s.result, !s.selecting {
            Curve(m: m, cursor: s.position, pick: s.seek).frame(height: s.blind ? 145 : 182)
          } else if !s.blind && !s.selecting && !s.pad {
            Text("Para medir otra zona, haz clic dentro de la imagen.").foregroundStyle(mute)
          }
        } else {
          Spacer()
          Text(s.error ?? "Error de lectura").font(.headline)
          Button("Elegir otro archivo") { s.open() }.buttonStyle(Action(primary: true))
          Spacer()
        }
      } else {
        home
      }
      HStack {
        Label("Procesamiento local", systemImage: "lock.fill")
        if s.finger && s.url != nil {
          Text(s.focus == nil ? s.lightLevel.title : (s.lightLevel == .anatomy || s.lightLevel == .consensus ? "Máximo · asistido" : s.lightLevel.title)).foregroundStyle(teal)
            .bold()
        }
        Spacer()
        Text(
          "Prototipo de investigación · Sin validación clínica · No usar para decisiones asistenciales"
        )
      }.font(.system(size: 12)).foregroundStyle(mute)
    }.padding(.horizontal, 27).padding(.vertical, 21).frame(minWidth: 910, minHeight: 742)
      .foregroundStyle(ink).background(paper).tint(teal)
      .overlay { if hover { RoundedRectangle(cornerRadius: 16).stroke(teal, lineWidth: 4) } }
      .dropDestination(for: URL.self) { urls, _ in
        guard let file = urls.first, file.isFileURL else { return false }
        s.load(file)
        return true
      } isTargeted: {
        hover = $0
      }
      .sheet(isPresented: $guide) { helpView }
      .alert(
        "No se pudo guardar",
        isPresented: Binding(get: { s.message != nil }, set: { _ in s.message = nil })
      ) {
        Button("Aceptar") { s.message = nil }
      } message: {
        Text(s.message ?? "")
      }
      .preferredColorScheme(.light)
  }
}
@main struct CapilarApp: App {
  @StateObject var study = Study()
  var body: some Scene {
    Window("Capilar 2.1.16", id: "main") {
      Content(s: study).onOpenURL { study.load($0) }.onDisappear { study.clear() }
    }.defaultSize(width: 1040, height: 810).windowResizability(.contentMinSize)
      .commands {
        CommandGroup(replacing: .newItem) {
          Button("Abrir video…") { study.open() }.keyboardShortcut("o")
        }
      }
  }
}

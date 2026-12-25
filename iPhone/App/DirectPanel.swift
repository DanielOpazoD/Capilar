#if os(iOS)
  import SwiftUI
  import UniformTypeIdentifiers

  private struct DirectDocument: FileDocument {
    static var readableContentTypes: [UTType] { [.json] }
    let summary: DirectCapture.Summary
    let format: DirectCapture.Export

    init(_ summary: DirectCapture.Summary, format: DirectCapture.Export) {
      self.summary = summary
      self.format = format
    }
    init(configuration: ReadConfiguration) throws { throw CocoaError(.fileReadUnsupportedScheme) }
    func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper {
      FileWrapper(regularFileWithContents: try summary.data(for: format))
    }
  }

  struct DirectPanel: View {
    let summary: DirectCapture.Summary
    let signal: DirectSignal564?
    let close: () -> Void
    @State private var warning = false
    @State private var exporting = false
    @State private var format = DirectCapture.Export.summary
    @State private var message = ""

    private func number(_ x: Double) -> String {
      x.formatted(.number.precision(.fractionLength(3)))
    }

    private func group(_ title: String, _ values: DirectCapture.Changes) -> some View {
      VStack(alignment: .leading, spacing: 5) {
        Text(title).font(.headline)
        LabeledContent(
          "Cambios de al menos 0,5 niveles", value: "\(values.informative) de \(values.comparable)")
        if let error = values.meanAbsoluteError {
          LabeledContent("Error medio absoluto del cambio", value: number(error))
        }
        if let error = values.meanAbsoluteChromaError {
          LabeledContent("Error del cambio normalizado", value: number(error) + " pp")
        }
        if values.informative > 0 {
          LabeledContent("Atenuados ≥25 %", value: "\(values.attenuated) de \(values.informative)")
          LabeledContent("Casi borrados", value: String(values.erased))
          LabeledContent("Con signo invertido", value: String(values.inverted))
        } else {
          Text("Sin cambios de al menos medio nivel.").foregroundStyle(.yellow)
        }
        if values.weak > 0 {
          Text("Cambios débiles · 0,1 a menos de 0,5 niveles").bold()
          LabeledContent("Casi borrados", value: "\(values.weakErased) de \(values.weak)")
          LabeledContent("Con signo invertido", value: "\(values.weakInverted) de \(values.weak)")
        }
      }
    }

    private var quality: some View {
      VStack(alignment: .leading, spacing: 6) {
        Text("Calidad de la comparación").font(.headline)
        LabeledContent("Cuadros emparejados", value: String(summary.pairs))
        LabeledContent("Desfase máximo", value: "\(summary.maximumOffsetUS) µs")
        LabeledContent("Descartados por cámara", value: String(summary.dropped))
        LabeledContent("Omitidos al escribir", value: String(summary.skipped))
        LabeledContent("Saltos mayores de 50 ms", value: String(summary.gaps))
        LabeledContent("Ajustes inestables o ausentes", value: String(summary.unstable))
        DisclosureGroup("Cambios respecto al primer bloqueo") {
          LabeledContent("Sin bloqueo confirmado", value: String(summary.unconfirmed))
          LabeledContent("Exposición o ISO", value: String(summary.exposureChanges))
          LabeledContent("Balance de blancos", value: String(summary.balanceChanges))
          LabeledContent("Enfoque", value: String(summary.focusChanges))
          Text("Los recuentos pueden coincidir en un mismo fotograma.")
        }.tint(Palette.jade)
        LabeledContent("Sin seguimiento común", value: String(summary.lost))
        if let px = summary.maximumShiftPixels {
          LabeledContent("Desplazamiento común máximo", value: number(px) + " px")
        }
        let available = summary.zones.map(\.valid)
        if let center = summary.zones.first(where: { $0.number == 7 }) {
          LabeledContent("Pares útiles en el centro", value: "\(center.valid) de \(summary.pairs)")
        }
        if let signal = summary.signal {
          let cameraOnly = signal.frames.reduce(0) { total, frame in
            total + frame.zones.filter { $0.status == .movieClipped }.count
          }
          LabeledContent(
            "Muestras útiles solo en cámara por recorte del MOV", value: String(cameraOnly))
        }
        LabeledContent(
          "Pares útiles según zona", value: "\(available.min() ?? 0) a \(available.max() ?? 0)")
        Text(
          "Cada zona busca su propia textura cerca de la posición común. Una corrección local puede deberse a deformación, movimiento o error de seguimiento."
        )
        Text(
          "Solo se comparan tramos continuos con exposición, balance de blancos y enfoque estables. El dedo que comprime puede interrumpir el seguimiento. La textura por sí sola no confirma la identidad del tejido."
        )
      }
    }

    private func localDetails(_ z: DirectCapture.Zone) -> some View {
      VStack(alignment: .leading, spacing: 5) {
        if let local = z.local {
          LabeledContent("Textura confirmada", value: "\(local.tracked) de \(local.tested)")
          if local.tested > local.tracked {
            Text(
              "Textura débil \(local.weakTexture) · Ambigua \(local.ambiguous) · Sin coincidencia \(local.mismatch) · En el límite \(local.edge)"
            )
            .foregroundStyle(.yellow)
          }
          if let mean = local.meanResidualPixels, let peak = local.maximumResidualPixels {
            LabeledContent("Correcciones locales", value: String(local.corrected))
            Text("Desplazamiento relativo medio \(number(mean)) px y máximo \(number(peak)) px.")
          }
        }
        if let error = z.short.meanAbsoluteChromaError {
          LabeledContent("Error normalizado en 250 ms", value: number(error) + " pp")
        }
        if let error = z.long.meanAbsoluteChromaError {
          LabeledContent("Error normalizado en 1 s", value: number(error) + " pp")
        }
      }
    }

    private var details: some View {
      DisclosureGroup("Detalles de las 13 zonas") {
        VStack(alignment: .leading, spacing: 10) {
          Text(
            "Zonas ordenadas desde arriba hacia abajo y de izquierda a derecha. La zona 7 es el centro. El error medio de cada canal se expresa en niveles de 0 a 255."
          )
          ForEach(summary.zones, id: \.number) { z in
            Divider().overlay(.white)
            Text("Zona \(z.number) · \(z.valid) pares útiles · \(z.clipped) con recorte").bold()
            localDetails(z)
            if let r = z.redError, let g = z.greenError, let b = z.blueError {
              Text("R \(number(r)) · G \(number(g)) · B \(number(b))")
              LabeledContent("Atenuados en 250 ms", value: losses(z.short))
              LabeledContent("Atenuados en 1 s", value: losses(z.long))
            }
          }
        }.padding(.top, 6)
      }.tint(Palette.jade)
    }

    private func losses(_ x: DirectCapture.Changes) -> String {
      x.informative > 0 ? "\(x.attenuated) de \(x.informative)" : "Sin datos"
    }

    private var save: some View {
      VStack(alignment: .leading, spacing: 8) {
        Picker("Archivo a guardar", selection: $format) {
          Text("Resumen 334").tag(DirectCapture.Export.summary)
          if summary.calibration != nil {
            Text("Calibración 340 · 250 ms").tag(DirectCapture.Export.calibration)
          }
          if summary.signal != nil {
            Text("Serie 450 · cada cuadro").tag(DirectCapture.Export.signal)
          }
        }.pickerStyle(.menu).tint(.white).disabled(exporting || warning)
        switch format {
        case .summary:
          Text(
            "Solo métricas agregadas. Sin video, señales por fotograma, fecha ni identificadores. Puede contener información sensible."
          )
        case .calibration:
          Text(
            "Cambios RGB por zona y por 250 ms, antes y después de guardar. Esta serie temporal es sensible. Omite los tramos sin suficientes pares válidos."
          ).foregroundStyle(.yellow)
        case .signal:
          Text(
            "Serie sensible de cambios RGB por zona y cuadro en cámara y MOV. Incluye tiempos relativos e interrupciones. El primer color utilizable de cada zona sirve de origen y puede diferir del reposo. Sin imágenes."
          ).foregroundStyle(.yellow)
        }
        Button("Guardar archivo…") { warning = true }
          .buttonStyle(WideAction(light: true))
          .confirmationDialog(
            "Exporta solo con autorización. Para mantenerlo local elige En mi iPhone.",
            isPresented: $warning, titleVisibility: .visible
          ) {
            Button("Elegir destino") { exporting = true }
            Button("Cancelar", role: .cancel) {}
          }
          .fileExporter(
            isPresented: $exporting, document: DirectDocument(summary, format: format),
            contentType: .json,
            defaultFilename: format.filename
          ) { result in
            switch result {
            case .success: message = "Se guardó el archivo."
            case .failure: message = "No se guardó el archivo."
            }
          }
        if !message.isEmpty { Text(message) }
        Button("Volver al inicio", action: close).buttonStyle(WideAction(light: true))
      }
    }

    var body: some View {
      ScrollView {
        VStack(alignment: .leading, spacing: 16) {
          Text("Captura directa 450").font(.title2.bold())
          Text(
            "La misma toma antes y después de guardar en H.264. Se compara el cambio de rojo menos verde en 13 zonas. Incluye las conversiones de color. No mide T90."
          ).font(.callout)
          if summary.lost == summary.pairs
            || summary.zones.allSatisfy({ $0.local?.tracked == 0 && ($0.local?.tested ?? 0) > 0 })
          {
            Text(
              "Sin seguimiento fiable. Repite con la yema descubierta al inicio, buen foco y sin brillo."
            ).foregroundStyle(.yellow)
          } else if !summary.qualified {
            Text("Comparación parcial. Revisa los cambios disponibles y los avisos de captura.")
              .foregroundStyle(.yellow)
          }
          group("Cambio en 250 ms", summary.short)
          group("Cambio en 1 segundo", summary.long)
          Text(
            "El error normalizado usa (R−G)/(R+G) y se expresa en puntos porcentuales (pp). Se comparan exactamente las mismas ventanas en ambas escalas."
          )
          Text(
            "Se cuentan ventanas superpuestas de cada zona. Casi borrado significa que queda como máximo un 10 % del cambio. Las inversiones también cuentan como atenuaciones. Un cambio débil puede deberse al ruido."
          )
          Divider().overlay(.white)
          quality
          details
          if let signal {
            DisclosureGroup("Señal y referencia personal 564") {
              DirectSignalPanel(signal: signal).padding(.top, 8)
            }.tint(Palette.jade)
          }
          save
        }.font(.footnote).monospacedDigit().padding(.bottom, 12)
      }
    }
  }
#endif

#if os(iOS)
  /// Los círculos conservan la guía de Directa 450. Los cuadrados solo
  /// aparecen cuando el modo de cámara también muestrea la periferia.
  struct DirectReticle564: View {
    let width: CGFloat
    let includeRing: Bool

    @ViewBuilder private func marks<S: Shape>(
      _ shape: S, _ color: Color, _ positions: [DirectCapture.Shift]
    ) -> some View {
      ForEach(positions.indices, id: \.self) { i in
        let pos = positions[i]
        shape.stroke(color, lineWidth: 1)
          .frame(width: width / 40, height: width / 40)
          .offset(x: width * CGFloat(pos.x) / 1080, y: width * CGFloat(pos.y) / 1080)
          .accessibilityHidden(true)
      }
    }

    var body: some View {
      ZStack {
        marks(Circle(), .cyan, DirectCapture.locations)
        if includeRing { marks(Rectangle(), .orange, DirectCapture.ring568) }
      }
    }
  }

  private struct SignalDocument564: FileDocument {
    static var readableContentTypes: [UTType] { [.json] }
    let signal: DirectSignal564
    init(_ signal: DirectSignal564) { self.signal = signal }
    init(configuration: ReadConfiguration) throws { throw CocoaError(.fileReadUnsupportedScheme) }
    func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper {
      FileWrapper(regularFileWithContents: try signal.data())
    }
  }

  /// El eje temporal sigue las marcas de cámara. Un hueco o una pérdida de
  /// seguimiento corta el trazo para no sugerir una trayectoria inventada.
  private struct DirectCurve564: View {
    let signal: DirectSignal564
    let index: Int
    let witness: Int?

    private func amount(_ x: Double) -> String {
      x.formatted(.number.precision(.fractionLength(2)))
    }

    var body: some View {
      let frames = signal.frames
      let direct = frames.map { $0.zones[index].camera?.first }
      let comparison = frames.map { frame -> Double? in
        if let witness { return frame.ring?[witness].camera?.first }
        return frame.zones[index].movie?.first
      }
      let range = max(0.01, (direct + comparison).compactMap { $0 }.map { abs($0) }.max() ?? 0)
      let end = Double(max(1, frames.last?.cameraUS ?? 0, frames.last?.movieUS ?? 0))
      let paired = signal.path == .paired
      VStack(alignment: .leading, spacing: 6) {
        HStack {
          Label("Cámara", systemImage: "minus").foregroundStyle(.cyan)
          if paired { Label("MOV", systemImage: "minus").foregroundStyle(.orange) }
          if let witness {
            Label("T\(witness + 1)", systemImage: "minus").foregroundStyle(.orange)
          }
          Spacer()
          Text("22 × Δln(R/G)")
        }.bold()
        HStack(spacing: 8) {
          VStack(alignment: .trailing) {
            Text(amount(range))
            Spacer()
            Text("0")
            Spacer()
            Text(amount(-range))
          }.font(.caption)
          Canvas { context, size in
            let half = size.height / 2
            let band = min(1, Double(signal.windowUS) / end) * size.width
            context.fill(
              Path(CGRect(x: 0, y: 0, width: band, height: size.height)),
              with: .color(.white.opacity(0.07)))
            var baseline = Path()
            baseline.move(to: CGPoint(x: 0, y: half))
            baseline.addLine(to: CGPoint(x: size.width, y: half))
            context.stroke(
              baseline, with: .color(.white.opacity(0.6)),
              style: StrokeStyle(lineWidth: 1, dash: [3, 4]))
            func draw(_ samples: [Double?], _ color: Color, decoded: Bool) {
              var path = Path()
              var previous: Int64?
              for i in frames.indices {
                let frame = frames[i]
                guard let value = samples[i] else {
                  previous = nil
                  continue
                }
                let time = decoded ? (frame.movieUS ?? frame.cameraUS) : frame.cameraUS
                let point = CGPoint(
                  x: Double(time) / end * size.width, y: half * (1 - value / range))
                if let previous, !frame.gap, time - previous <= 50_000 {
                  path.addLine(to: point)
                } else {
                  path.move(to: point)
                  context.fill(
                    Path(ellipseIn: CGRect(x: point.x - 1, y: point.y - 1, width: 2, height: 2)),
                    with: .color(color))
                }
                previous = time
              }
              context.stroke(path, with: .color(color), lineWidth: decoded ? 1.25 : 1.8)
            }
            draw(direct, .cyan, decoded: false)
            if paired || witness != nil { draw(comparison, .orange, decoded: paired) }
          }.accessibilityHidden(true)
        }.frame(height: 155)
        HStack {
          Text("0 s")
          Spacer()
          Text("Desde el inicio de la toma")
          Spacer()
          Text(amount(end / 1_000_000) + " s")
        }.font(.caption)
      }
      .padding(12)
      .background(Color.white.opacity(0.06), in: RoundedRectangle(cornerRadius: 14))
    }
  }

  struct DirectSignalPanel: View {
    let signal: DirectSignal564
    @State private var index = 6
    @State private var witness = -1
    @State private var warning = false
    @State private var exporting = false
    @State private var message = ""

    private func reference(_ r: DirectSignal564.Reference) -> String {
      switch r.state {
      case .missing: "Faltan muestras iniciales"
      case .unstable: "Color inicial inestable"
      case .ready: "Referencia disponible"
      }
    }

    private var save: some View {
      VStack(alignment: .leading, spacing: 8) {
        Text(
          "La serie es sensible. Incluye tiempos relativos, color y, si están disponibles, textura, giro y ajustes de cámara. Se omiten imágenes, fechas, colores absolutos e identificadores."
        )
        Button(signal.auxiliary570 == nil ? "Guardar señal 564…" : "Guardar señal 570…") { warning = true }
          .buttonStyle(WideAction(light: true))
          .confirmationDialog(
            "Exporta solo con autorización. Para mantenerlo local elige En mi iPhone.",
            isPresented: $warning, titleVisibility: .visible
          ) {
            Button("Elegir destino") { exporting = true }
            Button("Cancelar", role: .cancel) {}
          }
          .fileExporter(
            isPresented: $exporting, document: SignalDocument564(signal),
            contentType: .json, defaultFilename: signal.auxiliary570 == nil ? "Senal-Capilar-564" : "Senal-Capilar-570"
          ) { result in
            switch result {
            case .success: message = "Se guardó la señal."
            case .failure: message = "No se guardó la señal."
            }
          }
        if !message.isEmpty { Text(message) }
      }
    }

    var body: some View {
      let paired = signal.path == .paired
      let changes = signal.changes
      let frames = signal.frames
      let count = frames.filter { $0.zones[index].camera != nil }.count
      VStack(alignment: .leading, spacing: 13) {
        Text(paired ? "Referencia personal 564" : "Captura directa 570").font(.title2.bold())
        Text(
          paired
            ? "La señal de cámara se compara con los cuadros emparejados del MOV."
            : "Se midió el color de 13 zonas antes de comprimir la imagen. Esta prueba no guarda video ni calcula T90."
        )
        LabeledContent("Zonas con referencia inicial", value: "\(signal.readyCount) de 13")
        LabeledContent("Cuadros de cámara", value: String(frames.count))
        LabeledContent("Descartados por cámara", value: String(signal.dropped))
        LabeledContent("Interrupciones de la serie", value: String(signal.gaps))
        if let aux = signal.auxiliary570 {
          let matched = aux.samples.compactMap { $0.spin }
          LabeledContent("Cuadros con giro sincronizado", value:"\(matched.count) de \(frames.count)")
          if !matched.isEmpty {
            let peak = matched.map { abs($0.offsetUS) }.max() ?? 0
            LabeledContent("Desfase máximo", value:String(format:"%.1f ms",Double(peak)/1000))
          }
          if let ratios = aux.ambientRatio {
            let ok = ratios.compactMap { $0 }.sorted()
            LabeledContent("Zonas con comparación de luz", value:"\(ok.count) de 21")
            if !ok.isEmpty {
              let ratio = (ok[(ok.count-1)/2]+ok[ok.count/2])/2
              LabeledContent("Verde antes / después de encender", value:String(format:"%.2f",ratio))
            }
            Text("El cociente compara niveles de imagen. La luz automática del teléfono y el movimiento pueden alterarlo.").font(.footnote)
          }
        }
        if paired { LabeledContent("Omitidos al escribir el MOV", value: String(signal.skipped)) }
        if signal.readyCount == 0 {
          Text(
            "Sin referencia estable. Repite la toma con la yema descubierta e inmóvil durante los dos primeros segundos."
          ).foregroundStyle(.yellow)
        } else {
          Divider().overlay(.white)
          HStack {
            Text("Cambio de color").font(.headline)
            Spacer()
            Picker("Zona a revisar", selection: $index) {
              ForEach(0..<13, id: \.self) { i in
                Text(i == 6 ? "Zona 7 · centro" : "Zona \(i+1)").tag(i)
              }
            }.pickerStyle(.menu).tint(.white)
          }
          if signal.references[index].state == .ready {
            if let ring = signal.ringReferences {
              HStack {
                Text("Testigo exterior")
                Spacer()
                Picker("Comparar con testigo", selection: $witness) {
                  Text("Ninguno").tag(-1)
                  ForEach(ring.indices, id: \.self) { i in
                    Text("T\(i + 1)").tag(i)
                  }
                }.pickerStyle(.menu).tint(.white)
              }
              Text(
                "T1 está arriba, T3 a la derecha, T5 abajo y T7 a la izquierda. El testigo también puede estar comprimido o quedar fuera del dedo."
              )
              if ring.indices.contains(witness) {
                if ring[witness].state == .ready {
                  let valid = frames.filter { $0.ring?[witness].camera != nil }.count
                  LabeledContent("Cuadros del testigo", value: "\(valid) de \(frames.count)")
                } else {
                  Text(reference(ring[witness]) + " en el testigo.").foregroundStyle(.yellow)
                }
              }
            }
            DirectCurve564(signal: signal, index: index, witness: witness >= 0 ? witness : nil)
            LabeledContent("Cuadros utilizables", value: "\(count) de \(frames.count)")
            Text(
              "La línea de cero representa la mediana del primer segundo sombreado. Los huecos indican señal ausente o incierta. El tiempo se cuenta desde el inicio de la captura."
            )
          } else {
            Text(reference(signal.references[index]) + " en esta zona. Elige otra.")
              .foregroundStyle(.yellow)
          }
          Text(
            "La estabilidad inicial no confirma que el dedo estuviera en reposo. El seguimiento por textura puede fallar después de presionar."
          )
          DisclosureGroup("Referencias de las 13 zonas") {
            VStack(alignment: .leading, spacing: 8) {
              Text(
                "De arriba abajo y de izquierda a derecha. Cada recuento corresponde al primer segundo."
              )
              ForEach(signal.references.indices, id: \.self) { i in
                let ref = signal.references[i]
                LabeledContent("Zona \(i+1) · \(ref.count) cuadros", value: reference(ref))
              }
            }.padding(.top, 6)
          }.tint(Palette.jade)
          Divider().overlay(.white)
          Text("Cambios débiles en 250 ms").font(.headline)
          if signal.ringReferences != nil {
            Text("Estos recuentos incluyen solo las 13 zonas interiores.")
          }
          LabeledContent("Ventanas de cámara", value: "\(changes.weak) de \(changes.windows)")
          if paired && changes.paired > 0 {
            LabeledContent("Con MOV utilizable", value: String(changes.paired))
            LabeledContent(
              "Conservados en el MOV", value: "\(changes.preserved) de \(changes.paired)")
            LabeledContent("Casi borrados", value: String(changes.erased))
            LabeledContent("Invertidos", value: String(changes.inverted))
            Text(
              "Se considera conservado un cambio con el mismo signo y amplitud entre el 75 y el 125 % de la original. Casi borrado significa que queda como máximo el 10 %."
            )
          }
          Text(
            "Se cuentan ventanas superpuestas por zona después del primer segundo. Se consideran débiles los cambios de rojo menos verde de 0,1 a menos de 0,5 niveles. Pueden deberse al ruido."
          )
          save
        }
      }.font(.footnote).monospacedDigit().padding(.bottom, 12)
    }
  }
#endif

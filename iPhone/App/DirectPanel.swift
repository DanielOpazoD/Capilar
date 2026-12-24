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
          LabeledContent("Muestras útiles solo en cámara por recorte del MOV", value: String(cameraOnly))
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
          Text("Solo métricas agregadas. Sin video, señales por fotograma, fecha ni identificadores. Puede contener información sensible.")
        case .calibration:
          Text("Cambios RGB por zona y por 250 ms, antes y después de guardar. Esta serie temporal es sensible. Omite los tramos sin suficientes pares válidos.").foregroundStyle(.yellow)
        case .signal:
          Text("Serie sensible de cambios RGB por zona y cuadro en cámara y MOV. Incluye tiempos relativos e interrupciones. El primer color utilizable de cada zona sirve de origen y puede diferir del reposo. Sin imágenes.").foregroundStyle(.yellow)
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
          save
        }.font(.footnote).monospacedDigit().padding(.bottom, 12)
      }
    }
  }
#endif

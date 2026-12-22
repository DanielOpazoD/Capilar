#if os(iOS)
  import SwiftUI
  import UniformTypeIdentifiers

  private struct DirectDocument: FileDocument {
    static var readableContentTypes: [UTType] { [.json] }
    let summary: DirectCapture.Summary

    init(_ summary: DirectCapture.Summary) { self.summary = summary }
    init(configuration: ReadConfiguration) throws { throw CocoaError(.fileReadUnsupportedScheme) }
    func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper {
      let encoder = JSONEncoder()
      encoder.outputFormatting = [.sortedKeys, .prettyPrinted]
      return FileWrapper(regularFileWithContents: try encoder.encode(summary))
    }
  }

  struct DirectPanel: View {
    let summary: DirectCapture.Summary
    let close: () -> Void
    @State private var warning = false
    @State private var exporting = false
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
        LabeledContent("Sin seguimiento", value: String(summary.lost))
        if let px = summary.maximumShiftPixels {
          LabeledContent("Desplazamiento máximo", value: number(px) + " px")
        }
        Text(
          "Solo se comparan tramos continuos con exposición, balance de blancos y enfoque estables. El dedo que comprime puede interrumpir el seguimiento. La textura por sí sola no confirma la identidad del tejido."
        )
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
        Text(
          "El resumen contiene solo métricas agregadas. No incluye video, señales por fotograma, fecha ni identificadores. Puede contener información sensible."
        )
        Button("Guardar resumen 328…") { warning = true }.buttonStyle(WideAction(light: true))
          .confirmationDialog(
            "Exporta solo con autorización. Para mantenerlo local elige En mi iPhone.",
            isPresented: $warning, titleVisibility: .visible
          ) {
            Button("Elegir destino") { exporting = true }
            Button("Cancelar", role: .cancel) {}
          }
          .fileExporter(
            isPresented: $exporting, document: DirectDocument(summary),
            contentType: .json, defaultFilename: "Resumen-Capilar-328"
          ) { result in
            switch result {
            case .success: message = "Se guardó el resumen."
            case .failure: message = "No se guardó el resumen."
            }
          }
        if !message.isEmpty { Text(message) }
        Button("Volver al inicio", action: close).buttonStyle(WideAction(light: true))
      }
    }

    var body: some View {
      ScrollView {
        VStack(alignment: .leading, spacing: 16) {
          Text("Captura directa 328").font(.title2.bold())
          Text(
            "La misma toma antes y después de guardar en H.264. Se compara el cambio de rojo menos verde en 13 zonas. Incluye las conversiones de color. No mide T90."
          ).font(.callout)
          if summary.lost == summary.pairs {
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

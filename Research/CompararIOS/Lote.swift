import Foundation

/// Prueba de la presentación para iPhone sobre el descodificador del Mac.
/// Al ejecutable se le pasan solo los MP4. Las etiquetas quedan fuera del proceso.
@main struct MobileTrial {
  static func main() throws {
    for path in CommandLine.arguments.dropFirst() {
      try autoreleasepool {
        let file = URL(fileURLWithPath: path)
        var row: [String:Any] = ["id": file.deletingPathExtension().lastPathComponent]
        do {
          let raw = try PhoneReading.analyze(file)
          let visible = try? raw.forPresentation()
          precondition((visible == nil) == raw.rejectReflection)
          precondition((visible?.seconds != nil) == (raw.quality.reportPoint && !raw.rejectReflection))
          row["blocked"] = visible == nil
          row["point"] = raw.quality.reportPoint
          row["t90"] = raw.quality.crossing.value
          row["glare"] = raw.quality.glareWarning
          row["learnedLight"] = raw.measurement.colorEstimate?.light
          row["compensated"] = raw.measurement.pulp?.gains != nil
        } catch let e as Problem {
          row["reason"] = e.message
        }
        let data = try JSONSerialization.data(withJSONObject: row, options: [.sortedKeys])
        print(String(decoding: data, as: UTF8.self))
      }
    }
  }
}

import Foundation

@main struct Trial {
  static func main() throws {
    guard let model = SourceRisk.bundled, model.schema == 1, model.count == 57 else {
      throw Problem("No se pudo cargar el selector")
    }
    for path in CommandLine.arguments.dropFirst() {
      try autoreleasepool {
        let file = URL(fileURLWithPath:path)
        var row: [String:Any] = ["id":file.deletingPathExtension().lastPathComponent]
        do {
          let raw = try PhoneReading.analyze(file)
          let reading = try raw.forPresentation()
          let q = reading.quality
          row["point"] = reading.seconds != nil
          row["t"] = q.crossing.value
          row["display"] = PhoneReading.format(q.crossing.value)
          row["onset"] = reading.measurement.clockStart
          row["lo"] = q.crossing.lower
          row["hi"] = q.crossing.upper
          row["limits"] = q.limitations.map(\.rawValue)
          row["glare"] = q.glareVotes
          row["priorOptional"] = reading.measurement.pointSupport?.proposed == true
          let candidate = model.review(reading.measurement)
          let combined = candidate?.accepted == true || SourceRisk.crossingModel?.crossingSupported(reading.measurement) == true
          precondition((reading.measurement.halfSecondCandidate ?? false) == (combined || LocalConsensus.accepts(reading.measurement)))
          row["candidate"] = candidate?.accepted == true
          row["score"] = candidate?.score
          row["cut"] = candidate?.threshold
          if ProcessInfo.processInfo.environment["FUENTES_ALTA"] == "1" {
            do { row["high"] = try HighRate.check(reading,file:file,model:model) }
            catch let problem as Problem { row["high"] = false; row["highReason"] = problem.message }
          }
          if candidate != nil { row["x"] = ColorRisk.features(reading.measurement) }
        } catch let e as Problem {
          row["reason"] = e.message
        }
        print(String(decoding:try JSONSerialization.data(withJSONObject:row,options:[.sortedKeys]),as:UTF8.self))
      }
    }
  }
}

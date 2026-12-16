import Foundation
import CryptoKit

@main struct Bench {
  static func main() throws {
    let timing = ProcessInfo.processInfo.environment["CAPILAR_TIMING"] == "1"
    for path in CommandLine.arguments.dropFirst() {
      try autoreleasepool {
        let file = URL(fileURLWithPath: path)
        var row: [String:Any] = ["id": file.deletingPathExtension().lastPathComponent]
        let start = DispatchTime.now().uptimeNanoseconds
        do {
          let raw = try PhoneReading.analyze(file)
          let visible = try? raw.forPresentation()
          row["ms"] = Double(DispatchTime.now().uptimeNanoseconds - start) / 1e6
          row["kind"] = visible == nil ? "reflejo" : visible?.seconds == nil ? "intervalo" : "cifra"
          let q = raw.quality
          row["t"] = q.crossing.value
          row["lo"] = q.crossing.lower
          row["hi"] = q.crossing.upper
          row["limits"] = q.limitations.map(\.rawValue)
          row["state"] = q.state.rawValue
          if visible != nil && !q.reportPoint && raw.measurement.pointSupport?.proposed == true &&
             !(q.glareWarning && raw.measurement.pulp?.gains != nil) {
            row["extra"] = raw.measurement.pointSupport?.reason
          }
          if !timing {
            let csv = visible?.csv(simulation:false) ?? raw.measurement.export14()
            row["sha"] = Data(SHA256.hash(data: Data(csv.utf8))).base64EncodedString()
          }
        } catch let e as Problem {
          row["ms"] = Double(DispatchTime.now().uptimeNanoseconds - start) / 1e6
          row["kind"] = "rechazo"
          row["reason"] = e.message
        }
        if !timing { row.removeValue(forKey:"ms") }
        print(String(decoding: try JSONSerialization.data(withJSONObject: row, options: [.sortedKeys]), as: UTF8.self))
      }
    }
  }
}

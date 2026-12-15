import Foundation
import CryptoKit
#if os(iOS)
import XCTest
@testable import Capilar
#endif

enum Parity {
  // Solo para los patrones sintéticos empaquetados. Permite separar una
  // diferencia de decodificación de otra en el motor o en la presentación.
  private static func diagnostic(_ url: URL) {
    let label = url.deletingPathExtension().lastPathComponent
    do {
      let clip = try Reader.read(url, preparingPulp: true)
      var hash = SHA256()
      for frame in clip.palm?.frames ?? [] { hash.update(data: Data(frame.bytes)) }
      let digest = hash.finalize().prefix(8).map { String(format:"%02x", $0) }.joined()
      let prefix = "Paridad \(label) RGB=\(digest) cuadros=\(clip.time.count)"
      do {
        let result = try PhoneReading.analyze(url)
        let m = result.measurement
        let q = result.quality
        let log = "\(prefix) retirada=\(m.clockStart) cruce=\(m.clockDuration) intervalo=\(result.interval) cifra=\(q.reportPoint) frenos=\(q.limitations.map(\.rawValue))\n"
        FileHandle.standardError.write(Data(log.utf8))
      } catch {
        FileHandle.standardError.write(Data("\(prefix) rechazo=\(error.localizedDescription)\n".utf8))
      }
    } catch { FileHandle.standardError.write(Data("Paridad \(label) error de lectura\n".utf8)) }
  }
  // Referencia fija producida por Capilar para Mac en 815fa6f.
  // Exigir la misma decisión, las mismas centésimas y menos de 5 ms internos.
  static func check(_ test: Bool, _ label: String) throws {
    if !test { throw Problem("Diferencia con la referencia en " + label) }
  }

  static func verify(_ fixtures: Bundle) throws {
    func file(_ name: String) throws -> URL {
      guard let url = fixtures.url(forResource: name, withExtension: "mp4") else {
        throw Problem("Falta el control " + name)
      }
      return url
    }
    let sample = try PhoneMovie.sample()
    let source = sample.url
    diagnostic(source)
    for name in ["Pulpejo", "Lento", "Destello", "Patron"] { diagnostic(try file(name)) }
    let screen = try PhoneReading.analyze(source)
    try check(screen.seconds != nil && PhoneReading.format(screen.seconds!) == "1,38", "cifra")
    try check(screen.interval == "1,05–1,62 s" && screen.quality.state == .stable, "rango")
    try check(abs(screen.measurement.clockStart - 2.566666667) < 0.005, "retirada")
    try check(abs(screen.measurement.clockDuration - 1.3827533385) < 0.005, "T90")
    try check(screen.measurement.box(at: screen.measurement.release) != nil, "pulpejo")
    try check(abs(screen.videoTime(screen.measurement.end).seconds - 3.94942) < 0.005, "reloj")
    let csv = screen.csv(simulation: true).split(separator: "\n")
    try check(csv.count == screen.measurement.t.count + 1 && csv.count > 2, "cuadros")
    try check(csv.allSatisfy { $0.split(separator: ",", omittingEmptySubsequences: false).count == 138 },
              "columnas")
    try check(csv[1].hasSuffix(",automatico,1"), "simulación")
    try check(screen.csv(simulation: false).contains(",automatico,0\n"), "medición")
    let short = try PhoneReading.analyze(file("Pulpejo"))
    try check(short.seconds == nil && short.interval == "1,58–2,07 s", "solo intervalo")
    try check(short.quality.state == .changing && short.quality.limitations.contains(.duration), "meseta")
    let slow = try PhoneReading.analyze(file("Lento"))
    try check(slow.seconds == nil && slow.interval == "4,13–9,09 s", "intervalo lento")
    try check(slow.measurement.pointSupport?.reason == "color_repetido", "panel de investigación")
    let artifact = try PhoneReading.analyze(file("Destello"))
    // Defecto de la referencia, no es un acierto. Preservar AMBOS avisos.
    try check(artifact.quality.glareWarning && artifact.measurement.colorEstimate?.light == true
              && artifact.warnings.first?.contains("falsa") == true, "doble aviso")
    try check(artifact.seconds.map(PhoneReading.format) == "2,06", "falso positivo conocido")
    var abstained = false
    let control = try file("Patron")
    do { _ = try PhoneReading.analyze(control) }
    catch let p as Problem { abstained = p.message.contains("punta estable") }
    try check(abstained, "abstención")
    try check(tryCopy(source), "copia temporal")
    try check(!FileManager.default.fileExists(atPath: tryCopyURL(source).path), "borrado temporal")
    try check(FileManager.default.fileExists(atPath: source.path), "conservar original")
  }

  private static func tryCopy(_ source: URL) throws -> Bool {
    let movie = try PhoneMovie.copy(source, from: .files)
    return try Data(contentsOf: movie.url) == Data(contentsOf: source)
  }
  private static func tryCopyURL(_ source: URL) throws -> URL {
    let movie = try PhoneMovie.copy(source, from: .photos)
    return movie.url
  }
}

#if os(iOS)
final class PhoneParityTests: XCTestCase {
  func testDecisionsAndFiles() throws {
    try Parity.verify(Bundle(for: Self.self))
  }
}
#else
@main enum Reference {
  static func main() throws {
    try Parity.verify(Bundle.main)
    print("Cinco videos sintéticos, presentación, tiempo, zonas, doble aviso, CSV y copias correctos.")
  }
}
#endif

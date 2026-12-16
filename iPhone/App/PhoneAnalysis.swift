import AVFoundation
import Foundation

/// Solo conserva una referencia a un vídeo propio. Las copias del selector de
/// Fotos pueden desaparecer en cuanto termina el bloque de importación.
final class PhoneMovie: @unchecked Sendable {
  enum Source: String {
    case photos = "Fotos", files = "Archivos", camera = "Cámara", demo = "Simulación"
  }
  let url: URL
  let source: Source
  private let folder: URL?
  private static var root: URL {
    FileManager.default.temporaryDirectory.appendingPathComponent("CapilarTomas", isDirectory: true)
  }

  private init(url: URL, source: Source, folder: URL?) {
    self.url = url
    self.source = source
    self.folder = folder
  }

  static func sample() throws -> PhoneMovie {
    guard let url = Bundle.main.url(forResource: "Ejemplo", withExtension: "mp4") else {
      throw Problem("Falta el ejemplo de simulación.")
    }
    return PhoneMovie(url: url, source: .demo, folder: nil)
  }

  static func fresh(_ source: Source, suffix: String = "mov") throws -> PhoneMovie {
    let directory = root.appendingPathComponent(UUID().uuidString, isDirectory: true)
    try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
    let ext = ["mov", "mp4", "m4v"].contains(suffix.lowercased()) ? suffix.lowercased() : "mov"
    return PhoneMovie(url: directory.appendingPathComponent("Toma." + ext), source: source, folder: directory)
  }

  static func copy(_ url: URL, from source: Source) throws -> PhoneMovie {
    guard url.isFileURL else { throw Problem("Selecciona un archivo de video.") }
    let scoped = url.startAccessingSecurityScopedResource()
    defer { if scoped { url.stopAccessingSecurityScopedResource() } }
    let meta = try url.resourceValues(forKeys: [.isRegularFileKey, .isSymbolicLinkKey])
    guard meta.isRegularFile == true, meta.isSymbolicLink != true else {
      throw Problem("Selecciona un video original.")
    }
    let movie = try fresh(source, suffix: url.pathExtension)
    // Sin exportación ni recompresión. No se escribe en el directorio original.
    try FileManager.default.copyItem(at: url, to: movie.url)
    return movie
  }

  static func clearAbandonedCopies() {
    // Solo al arrancar el proceso, antes de iniciar la primera importación.
    try? FileManager.default.removeItem(at: root)
  }

  deinit {
    if let folder { try? FileManager.default.removeItem(at: folder) }
  }
}

struct PhoneReading {
  static let version = "2.1.16"
  let measurement: Measurement
  let quality: RecoveryQuality
  let offset: Double
  let aspect: Double
  let length: Double
  let hdr: Bool

  // Una compensación global de luz no corrige necesariamente un reflejo local.
  // En iPhone pueden cambiar los votos y el clasificador al decodificar un MP4.
  // El filtro es solo de presentación. Nunca promueve un intervalo a cifra.
  var rejectReflection: Bool {
    quality.reportPoint && (measurement.colorEstimate?.light == true ||
                            (quality.glareWarning && measurement.pulp?.gains != nil))
  }

  func forPresentation() throws -> Self {
    if rejectReflection {
      throw Problem("Un posible reflejo puede imitar la recuperación del color. Repite la toma con luz difusa y evita el brillo sobre la yema.")
    }
    return self
  }

  var seconds: Double? { quality.reportPoint && !rejectReflection ? quality.crossing.value : nil }
  var interval: String {
    Self.format(quality.crossing.lower) + "–" + Self.format(quality.crossing.upper) + " s"
  }

  static func format(_ x: Double) -> String {
    String(format: "%.2f", locale: Locale(identifier: "en_US_POSIX"), x)
      .replacingOccurrences(of: ".", with: ",")
  }

  var status: String {
    switch quality.state {
    case .changing: return "Meseta no alcanzada"
    case .uncertain: return "Meseta sin confirmar"
    case .stable: return seconds == nil ? "Precisión limitada" : "Meseta observada"
    }
  }

  static func followUpMessage(observed:Double, needed:Double) -> String {
    let guide = "Graba al menos 10 s tras soltar y 15 s si a los 5 s el color sigue cambiando."
    guard observed.isFinite, needed.isFinite, observed>0, needed>observed,
          format(needed) != format(observed) else {
      return "El color final no quedó confirmado. " + guide
    }
    return "Solo hay " + format(observed) + " s de video desde la retirada. El análisis necesitaba al menos " +
           format(needed) + " s para comprobar el color final. " + guide
  }

  var warnings: [String] {
    var messages: [String] = []
    let light = measurement.colorEstimate?.light == true
    if light && quality.glareWarning {
      messages.append("Dos controles detectaron un posible reflejo. La medición puede ser falsa. Repite con luz difusa.")
    } else if light || quality.glareWarning || measurement.motorReview?.lightConflict == true {
      messages.append("Posible reflejo o cambio de iluminación. Repite con luz difusa.")
    }
    if quality.state != .stable || quality.limitations.contains(.duration) {
      let review = measurement.motorReview
      messages.append(Self.followUpMessage(observed:review?.followUp ?? 0, needed:review?.needed ?? 0))
    }
    if measurement.motorReview?.follow.state == .variable {
      messages.append("El color de la piel vecina también cambió. Mantén fija la luz.")
    }
    if measurement.motorReview?.localStatus == .conflict || measurement.motorReview?.localStatus == .limited {
      messages.append("El cambio local de color no confirma el cruce. Revisa la toma original.")
    }
    if hdr { messages.append("Video HDR. El procesamiento del color puede variar entre dispositivos.") }
    if quality.limitations.contains(.repeated) {
      messages.append("Hay cuadros que repiten el color cerca del cruce. Usa el video original.")
    }
    if quality.limitations.contains(.disagreement) {
      messages.append("El cruce y el ajuste de la curva dan tiempos distintos.")
    }
    if messages.isEmpty && seconds == nil {
      messages.append("Las comprobaciones del motor solo permiten estimar un intervalo.")
    }
    return messages
  }

  func csv(simulation: Bool) -> String {
    guard !rejectReflection else { return "" }
    let rows = measurement.export14().split(separator: "\n").enumerated().map { i, line in
      String(line) + (i == 0 ? ",modo,patron_sintetico" : ",automatico," + (simulation ? "1" : "0"))
    }
    return rows.joined(separator: "\n") + "\n"
  }

  // El reproductor usa el reloj de la pista. La medición parte del primer
  // cuadro útil y el cronómetro del primer movimiento de retirada.
  func videoTime(_ second: Double) -> CMTime {
    CMTime(seconds: min(length, max(0, second)) + offset, preferredTimescale: 60000)
  }

  static func analyze(_ url: URL, progress: (Double) -> Void = { _ in }) throws -> PhoneReading {
    try Task.checkCancellation()
    guard url.isFileURL else { throw Problem("El video debe estar disponible en el dispositivo.") }
    let asset = AVURLAsset(url: url)
    guard let track = asset.tracks(withMediaType: .video).first else {
      throw Problem("El archivo no contiene una pista de video compatible.")
    }
    let hdr = track.hasMediaCharacteristic(.containsHDRVideo)
    for part in track.segments where !part.isEmpty {
      let src = part.timeMapping.source.duration.seconds
      let dst = part.timeMapping.target.duration.seconds
      if src.isFinite, dst.isFinite, abs(src - dst) > 0.001 {
        throw Problem("El video cambia de velocidad. Selecciona la grabación original a velocidad normal.")
      }
    }
    guard asset.duration.seconds <= 40.001 else {
      throw Problem("Selecciona una sola maniobra de hasta 40 segundos.")
    }
    guard PadNet.shared != nil, ColorEnvelope.bundled != nil, PointSupport.bundled != nil,
          PointSupport.Policy.bundled != nil else {
      throw Problem("Faltan modelos de Capilar. Vuelve a instalar la aplicación.")
    }
    _ = try NailNetwork.shared.get()
    let clip = try Reader.read(url, preparingPulp: true, progress: progress)
    try Task.checkCancellation()
    progress(0.96)
    return try evaluate(clip, url: url, hdr: hdr)
  }

  static func evaluate(_ clip: Clip, url: URL, hdr: Bool) throws -> PhoneReading {
    let result = try Decision.run(clip, url: url, engine: Decision.engine(), level: .pulp)
    try Task.checkCancellation()
    guard result.pulp != nil, let q = result.quality, q.observed.count == 4,
          let length = clip.time.last, result.shot != nil,
          q.crossing.lower.isFinite, q.crossing.upper.isFinite, q.crossing.value.isFinite else {
      throw Problem("No se pudo confirmar una medición en el pulpejo.")
    }
    return PhoneReading(measurement: result, quality: q, offset: clip.offset, aspect: clip.aspect,
                        length: length, hdr: hdr)
  }
}

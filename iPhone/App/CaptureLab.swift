import AVFoundation
import Foundation

/// Muestras locales del mismo búfer que se envía al codificador. Las regiones
/// son fijas en el cuadro. El laboratorio no propone una medición de T90.
enum CaptureLab {
  typealias RGB = SIMD3<Double>

  /// Recibe la imagen directa antes de append y la imagen decodificada
  /// después de cerrar la toma. No retener el búfer fuera de record.
  protocol Probe: AnyObject, Sendable {
    func record(_ image: CVPixelBuffer, at time: Double, decoded: Bool) throws
    func sealSource() throws
  }
  enum Failure: Error {
    case encoding, dimensions, timing, decoding, incomplete
  }

  struct Sample: Sendable {
    let time: Double
    let colors: [RGB]

    static func read(_ image: CVPixelBuffer, time: Double) throws -> Sample {
      guard time.isFinite, CVPixelBufferGetPixelFormatType(image) == kCVPixelFormatType_32BGRA,
            CVPixelBufferLockBaseAddress(image, .readOnly) == kCVReturnSuccess else {
        throw Failure.dimensions
      }
      defer { CVPixelBufferUnlockBaseAddress(image, .readOnly) }
      let w = CVPixelBufferGetWidth(image), h = CVPixelBufferGetHeight(image)
      let row = CVPixelBufferGetBytesPerRow(image)
      guard min(w, h) >= 128, row >= 4*w,
            let p = CVPixelBufferGetBaseAddress(image)?.assumingMemoryBound(to: UInt8.self) else {
        throw Failure.dimensions
      }
      // Cruz central y ocho zonas periféricas dentro del círculo de encuadre.
      // Medias sobre cuadrados disjuntos. Nunca conservar imágenes en el perfil.
      let unit = max(1, Int(Double(min(w,h))*0.05))
      let r = max(1, unit/4)
      var means: [RGB] = []
      for j in -2...2 {
        for i in -2...2 where i*i+j*j <= 4 {
          let x = w/2 + i*unit, y = h/2 + j*unit
          var red = 0, green = 0, blue = 0
          for a in (y-r)...(y+r) {
            var pixel = p.advanced(by: row*a + 4*(x-r))
            for _ in 0...2*r {
              red += Int(pixel[2])
              green += Int(pixel[1])
              blue += Int(pixel[0])
              pixel += 4
            }
          }
          means.append(RGB(Double(red), Double(green), Double(blue)) / Double((2*r+1)*(2*r+1)))
        }
      }
      return Sample(time: time, colors: means)
    }
  }

  struct Report: Sendable {
    let matched, dropped, skipped, gaps: Int
    let maxOffsetMS, meanError, peakError, chromaChangeError: Double
    let channelError: RGB
    let chromaBias, worstChromaSpread: Double
  }

  // Emparejamiento por PTS. Con 30 Hz, 4 ms es menos de medio fotograma.
  // Sólo informar si se conserva cada muestra escrita, en el mismo orden.
  static func compare(_ source: [Sample], _ movie: [Sample],
                      dropped: Int = 0, skipped: Int = 0) throws -> Report {
    guard source.count == movie.count, source.count >= 2 else { throw Failure.incomplete }
    var lastSource = -Double.infinity, lastMovie = lastSource
    var sum = RGB.zero, peak = 0.0, maxTime = 0.0, difference = 0.0
    var gaps = 0, transitions = 0
    var previous = [Double](repeating: 0, count: 13)
    var chromaErrors = [[Double]](repeating: [], count: 13)
    var signedChroma = 0.0
    for (a, b) in zip(source, movie) {
      let offset = abs(a.time - b.time)
      guard a.time.isFinite, b.time.isFinite, a.time >= 0, b.time >= 0,
            a.time > lastSource, b.time > lastMovie, offset <= 0.004 else { throw Failure.timing }
      guard a.colors.count == 13, b.colors.count == 13 else { throw Failure.dimensions }
      maxTime = max(maxTime, offset)
      let gap = lastSource.isFinite && a.time-lastSource > 0.05
      if gap { gaps += 1 }
      for k in 0..<13 {
        let e = a.colors[k] - b.colors[k]
        let mag = RGB(abs(e.x), abs(e.y), abs(e.z))
        guard mag.x.isFinite && mag.y.isFinite && mag.z.isFinite else { throw Failure.dimensions }
        sum += mag
        peak = max(peak, mag.max())
        // Positivo si el MOV aumenta rojo menos verde respecto a la fuente.
        let chroma = e.y - e.x
        chromaErrors[k].append(chroma)
        signedChroma += chroma
        if lastSource.isFinite && !gap {
          difference += abs(chroma - previous[k])
          transitions += 1
        }
        previous[k] = chroma
      }
      lastSource = a.time
      lastMovie = b.time
    }
    guard transitions > 0 else { throw Failure.incomplete }
    let channelError = sum / Double(source.count*13)
    // Un sesgo estable puede cancelar al restar el reposo. Separarlo de
    // variaciones dentro de cada zona, sin mezclar regiones en el percentil.
    let trim = source.count / 20
    let spread = chromaErrors.map { errors -> Double in
      let sorted = errors.sorted()
      return sorted[sorted.count - 1 - trim] - sorted[trim]
    }.max() ?? 0
    return Report(matched: source.count, dropped: dropped, skipped: skipped, gaps: gaps,
                  maxOffsetMS: maxTime*1000, meanError: channelError.sum()/3,
                  peakError: peak, chromaChangeError: difference/Double(transitions),
                  channelError: channelError, chromaBias: signedChroma/Double(source.count*13),
                  worstChromaSpread: spread)
  }

  /// Una sola cola serial escribe. Al cerrar, el callback compara los perfiles
  /// sin volver a entrar en el delegado de captura.
  final class Take: @unchecked Sendable {
    enum Status { case waiting, recorded, limit }
    private let url: URL
    private let probe: Probe?
    private let writer: AVAssetWriter
    private let input: AVAssetWriterInput
    private let width, height: Int
    private var start: CMTime?
    private var frames: [Sample] = []
    private var dropped = 0, skipped = 0
    private var closing = false
    var count: Int { frames.count }
    var ready: Bool { input.isReadyForMoreMediaData }

    init(url: URL, width: Int, height: Int, bitrate: Int = 12_000_000, live: Bool = true,
         probe: Probe? = nil) throws {
      self.probe = probe
      self.url = url
      self.width = width
      self.height = height
      writer = try AVAssetWriter(outputURL: url, fileType: .mov)
      let settings: [String: Any] = [
        AVVideoCodecKey: AVVideoCodecType.h264,
        AVVideoWidthKey: width, AVVideoHeightKey: height,
        AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: bitrate,
                                         AVVideoExpectedSourceFrameRateKey: 30,
                                         AVVideoAllowFrameReorderingKey: false] as [String: Any]
      ]
      guard writer.canApply(outputSettings: settings, forMediaType: .video) else { throw Failure.encoding }
      input = AVAssetWriterInput(mediaType: .video, outputSettings: settings)
      input.expectsMediaDataInRealTime = live
      input.mediaTimeScale = 60_000
      guard writer.canAdd(input) else { throw Failure.encoding }
      writer.add(input)
      guard writer.startWriting() else { throw Failure.encoding }
    }

    func noteDrop() { dropped += 1 }

    func push(_ sample: CMSampleBuffer) throws -> Status {
      guard !closing, writer.status == .writing else { throw Failure.encoding }
      let pts = CMSampleBufferGetPresentationTimeStamp(sample)
      guard pts.isNumeric, let frame = CMSampleBufferGetImageBuffer(sample),
            CVPixelBufferGetWidth(frame) == width, CVPixelBufferGetHeight(frame) == height else {
        throw Failure.dimensions
      }
      if start == nil {
        start = pts
        writer.startSession(atSourceTime: pts)
      }
      guard let first = start else { throw Failure.timing }
      let time = CMTimeSubtract(pts, first).seconds
      guard time.isFinite, time >= 0, time > (frames.last?.time ?? -1) else { throw Failure.timing }
      if time >= 40 || frames.count >= 1200 { return .limit }
      guard ready else { skipped += 1; return .waiting }
      let profile = try Sample.read(frame, time: time)
      try probe?.record(frame, at:time, decoded:false)
      guard input.append(sample) else { throw Failure.encoding }
      frames.append(profile)
      return .recorded
    }

    func cancel() {
      if !closing && writer.status == .writing { writer.cancelWriting() }
      closing = true
    }

    func finish(_ completion: @escaping @Sendable (Result<Report, Error>) -> Void) {
      guard !closing, frames.count >= 2, writer.status == .writing else {
        cancel()
        completion(.failure(Failure.incomplete))
        return
      }
      closing = true
      input.markAsFinished()
      writer.finishWriting { [self] in
        guard writer.status == .completed else { completion(.failure(Failure.encoding)); return }
        Task.detached(priority: .userInitiated) { [self] in
          do {
            try probe?.sealSource()
            let movie = try await Self.decode(url, width, height, limit: frames.count, probe:probe)
            completion(.success(try compare(frames, movie, dropped: dropped, skipped: skipped)))
          } catch { completion(.failure(error)) }
        }
      }
    }

    static func decode(_ url: URL, _ width: Int, _ height: Int, limit: Int, probe: Probe? = nil) async throws -> [Sample] {
      let asset = AVURLAsset(url: url)
      guard let track = try await asset.loadTracks(withMediaType: .video).first else { throw Failure.decoding }
      let reader = try AVAssetReader(asset: asset)
      let output = AVAssetReaderTrackOutput(track: track, outputSettings: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA
      ])
      output.alwaysCopiesSampleData = false
      guard reader.canAdd(output) else { throw Failure.decoding }
      reader.add(output)
      guard reader.startReading() else { throw Failure.decoding }
      defer { if reader.status == .reading { reader.cancelReading() } }
      var result: [Sample] = []
      while let sample = output.copyNextSampleBuffer() {
        guard result.count < limit, let image = CMSampleBufferGetImageBuffer(sample),
              CVPixelBufferGetWidth(image) == width, CVPixelBufferGetHeight(image) == height else {
          throw Failure.dimensions
        }
        let time = CMSampleBufferGetPresentationTimeStamp(sample).seconds
        result.append(try Sample.read(image, time:time))
        try probe?.record(image, at:time, decoded:true)
      }
      guard reader.status == .completed else { throw Failure.decoding }
      return result
    }
  }
}

import AVFoundation
import CryptoKit
import Foundation

/// Prueba local sin seguimiento, detección de retirada ni cálculo de T90.
/// Emplear originales públicos o los ejemplos de simulación incluidos.
@main enum Ensayo {
  typealias Sample = PreviewLight.Sample
  static let publicDigest = "e96fac0639198166e312c90cea9b26bd75718cbe2999ab414b229cd46f6d8c0a"

  struct Problem: Error {
    let description: String
    init(_ description: String) { self.description = description }
  }

  struct Variant {
    let label: String
    let center: (Int, Int)?
    let redGain: Double
    var guide = PreviewLight()
    var samples = [Sample]()
    var last = PreviewLight.Advice.waiting

    init(_ label: String, center: (Int, Int)? = nil, redGain: Double = 1) {
      self.label = label
      self.center = center
      self.redGain = redGain
    }

    func snapshot(_ image: CVPixelBuffer) -> Sample? {
      guard center != nil || redGain != 1 else { return Sample.read(image) }
      let w = CVPixelBufferGetWidth(image), h = CVPixelBufferGetHeight(image)
      let size = center == nil ? (w,h) : (128,228)
      let origin = center.map { ($0.0 - size.0/2, $0.1 - size.1/2) } ?? (0,0)
      var ref: CVPixelBuffer?
      guard origin.0 >= 0, origin.1 >= 0, origin.0 + size.0 <= w, origin.1 + size.1 <= h,
            CVPixelBufferGetPixelFormatType(image) == kCVPixelFormatType_32BGRA,
            CVPixelBufferCreate(nil, size.0, size.1, kCVPixelFormatType_32BGRA,
                                nil, &ref) == kCVReturnSuccess, let copy = ref,
            CVPixelBufferLockBaseAddress(image, .readOnly) == kCVReturnSuccess else { return nil }
      defer { CVPixelBufferUnlockBaseAddress(image, .readOnly) }
      guard CVPixelBufferLockBaseAddress(copy, []) == kCVReturnSuccess else { return nil }
      let source = CVPixelBufferGetBaseAddress(image)!.assumingMemoryBound(to:UInt8.self)
      let target = CVPixelBufferGetBaseAddress(copy)!.assumingMemoryBound(to:UInt8.self)
      for y in 0..<size.1 {
        let a = source + (origin.1+y)*CVPixelBufferGetBytesPerRow(image) + origin.0*4
        let b = target + y*CVPixelBufferGetBytesPerRow(copy)
        b.update(from:a, count:size.0*4)
        if redGain != 1 {
          for x in 0..<size.0 {
            let index = x*4 + 2
            b[index] = UInt8(min(255,(Double(b[index])*redGain).rounded()))
          }
        }
      }
      CVPixelBufferUnlockBaseAddress(copy, [])
      return Sample.read(copy)
    }

    mutating func consume(_ image: CVPixelBuffer, _ time: Double) throws {
      let probe = self
      var frame: Sample?
      if let decision = guide.observe(at:time, sample:{
        frame = probe.snapshot(image)
        return frame
      }) {
        guard let frame else { throw Problem("No se pudo examinar el fotograma.") }
        samples.append(frame)
        last = decision
      }
    }

    func summary() throws -> [String:Any] {
      guard samples.count >= 5, last != .waiting else { throw Problem("Faltan fotogramas.") }
      func avg(_ values:[Double]) -> Double {
        (values.reduce(0,+)/Double(values.count)*10000).rounded()/10000
      }
      return ["variant":label, "n":samples.count, "final":last.rawValue,
              "nearRed":avg(samples.map(\.nearRed)), "white":avg(samples.map(\.white)),
              "dark":avg(samples.map(\.dark)), "lowDetailFrames":samples.filter(\.lowDetail).count]
    }
  }

  static func inspect(_ url: URL, publicSource: Bool) async throws -> [[String:Any]] {
    let digest = SHA256.hash(data:try Data(contentsOf:url)).map { String(format:"%02x",$0) }.joined()
    if publicSource && digest != publicDigest { throw Problem("El suplemento no coincide.") }
    let asset = AVURLAsset(url:url)
    guard let track = try await asset.loadTracks(withMediaType:.video).first else {
      throw Problem("Se necesita una pista de video.")
    }
    let reader = try AVAssetReader(asset:asset)
    let sink = AVAssetReaderTrackOutput(track:track,
        outputSettings:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA])
    guard reader.canAdd(sink) else { throw Problem("Salida BGRA no disponible.") }
    reader.add(sink)
    var variants = [Variant("centro")]
    if publicSource {
      variants += [Variant("recorte",center:(939,296)),
                   Variant("izquierda",center:(929,296)), Variant("derecha",center:(949,296)),
                   Variant("arriba",center:(939,286)), Variant("abajo",center:(939,306))]
    } else {
      variants += [Variant("R1.25",redGain:1.25),Variant("R1.50",redGain:1.50)]
    }
    guard reader.startReading() else { throw Problem("Falló la lectura.") }
    defer { reader.cancelReading() }
    let startSample = publicSource ? 382 : 0
    var index = 0
    var startTime:Double?
    while let buffer = sink.copyNextSampleBuffer() {
      defer { index += 1 }
      guard index >= startSample else { continue }
      let t = CMSampleBufferGetPresentationTimeStamp(buffer).seconds
      if startTime == nil { startTime = t }
      let elapsed = t-startTime!
      if elapsed > 1.0001 { break }
      guard let image = CMSampleBufferGetImageBuffer(buffer) else { throw Problem("Imagen ausente.") }
      if publicSource && (CVPixelBufferGetWidth(image) != 1920 || CVPixelBufferGetHeight(image) != 1080) {
        throw Problem("Geometría inesperada.")
      }
      for i in variants.indices { try variants[i].consume(image,elapsed) }
    }
    guard reader.status != .failed else { throw Problem("Fallo al decodificar.") }
    return try variants.map { try $0.summary() }
  }

  static func main() async throws {
    var stats = [String:[[String:Any]]]()
    for name in ["Ejemplo","Destello","Lento"] {
      let url = URL(fileURLWithPath:"iPhone/Fixtures/\(name).mp4")
      stats[name] = try await inspect(url,publicSource:false)
    }
    if let source = ProcessInfo.processInfo.environment["IMICRO"], !source.isEmpty {
      stats["I-MICRO"] = try await inspect(URL(fileURLWithPath:source),publicSource:true)
    }
    let data = try JSONSerialization.data(withJSONObject:stats, options:[.prettyPrinted,.sortedKeys])
    print(String(decoding:data,as:UTF8.self))
  }
}

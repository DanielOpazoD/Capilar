import AVFoundation
import CryptoKit
import Foundation

/// Archivo instrumental local. La cola de captura es la única escritora hasta
/// sealSource. La de lectura toma el relevo. Sólo cancel puede concurrir.
final class PairedCapture: CaptureLab.Probe, @unchecked Sendable {
  enum Failure: Error { case cancelled, image, timing, state, incomplete, size }
  static let width = 144, height = 256
  static let frameBytes = width*height*3*2
  static let maxMovie = 128 * 1024 * 1024
  static let magic = Data("CAP162V1".utf8)
  let url: URL
  private let movie: URL
  private let partial: URL
  private let writer: FileHandle
  private var checksum = SHA256()
  private var source = [Int64](), decoded = [Int64]()
  private var sealed = false, complete = false
  private let cancelLock = NSLock()
  private var cancelled = false

  init(movie: URL) throws {
    self.movie = movie
    let folder = movie.deletingLastPathComponent()
    url = folder.appendingPathComponent("Capilar-162.cap162")
    partial = folder.appendingPathComponent("Capilar-162.partial")
    var attributes: [FileAttributeKey:Any] = [.posixPermissions:0o600]
    #if os(iOS)
    attributes[.protectionKey] = FileProtectionType.complete
    #endif
    guard !FileManager.default.fileExists(atPath:partial.path),
          !FileManager.default.fileExists(atPath:url.path),
          FileManager.default.createFile(atPath:partial.path,contents:nil,attributes:attributes) else {
      throw Failure.state
    }
    writer = try FileHandle(forWritingTo:partial)
    try append(Self.magic)
  }

  deinit {
    try? writer.close()
    if !complete { try? FileManager.default.removeItem(at:partial) }
  }

  func cancel() {
    cancelLock.lock()
    cancelled = true
    cancelLock.unlock()
  }

  private func check() throws {
    cancelLock.lock()
    defer { cancelLock.unlock() }
    if cancelled { throw Failure.cancelled }
  }

  private func append(_ bytes: Data) throws {
    try check()
    try writer.write(contentsOf:bytes)
    checksum.update(data:bytes)
  }

  // 1080/144 = 1920/256 = 7,5. Cada semipíxel pesa uno y cada píxel
  // completo pesa dos en cada eje. La suma RGB cabe en UInt16 (255×225).
  // Conservar el numerador exacto permite analizar contrastes inferiores a
  // un nivel sin otra cuantización previa.
  static func reduce(_ image: CVPixelBuffer) throws -> Data {
    guard CVPixelBufferGetPixelFormatType(image) == kCVPixelFormatType_32BGRA,
          CVPixelBufferGetWidth(image) == 1080, CVPixelBufferGetHeight(image) == 1920,
          CVPixelBufferLockBaseAddress(image,.readOnly) == kCVReturnSuccess else { throw Failure.image }
    defer { CVPixelBufferUnlockBaseAddress(image,.readOnly) }
    let stride = CVPixelBufferGetBytesPerRow(image)
    guard stride >= 4320, let base = CVPixelBufferGetBaseAddress(image)?.assumingMemoryBound(to:UInt8.self)
    else { throw Failure.image }
    var result = Data(count:frameBytes)
    result.withUnsafeMutableBytes { raw in
      let values = raw.bindMemory(to:UInt16.self)
      for y in 0..<height {
        let y0 = y*15/2, halfY = y%2 == 0 ? 7 : 0
        for x in 0..<width {
          let x0 = x*15/2, halfX = x%2 == 0 ? 7 : 0
          var r = 0, g = 0, b = 0
          for j in 0..<8 {
            let p = base.advanced(by:(y0+j)*stride+4*x0)
            var rr = 0, gg = 0, bb = 0
            for i in 0..<8 {
              rr += Int(p[4*i+2])
              gg += Int(p[4*i+1])
              bb += Int(p[4*i])
            }
            let weight = (j == halfY ? 1 : 2)
            r += weight*(2*rr-Int(p[4*halfX+2]))
            g += weight*(2*gg-Int(p[4*halfX+1]))
            b += weight*(2*bb-Int(p[4*halfX]))
          }
          let k = (y*width+x)*3
          values[k] = UInt16(r).littleEndian
          values[k+1] = UInt16(g).littleEndian
          values[k+2] = UInt16(b).littleEndian
        }
      }
    }
    return result
  }

  func record(_ image: CVPixelBuffer, at time: Double, decoded replay: Bool) throws {
    try check()
    guard sealed == replay, !complete else { throw Failure.state }
    guard time.isFinite, time >= 0, time < 40.005 else { throw Failure.timing }
    let stamp = Int64((time*1_000_000).rounded())
    if replay {
      guard (decoded.count < source.count), stamp > (decoded.last ?? -1),
            abs(stamp-source[decoded.count]) <= 4000 else { throw Failure.timing }
    } else {
      guard (source.count < 1200), stamp > (source.last ?? -1), stamp < 40_000_000 else { throw Failure.timing }
    }
    try append(Self.reduce(image))
    if replay { decoded.append(stamp) } else { source.append(stamp) }
  }

  func sealSource() throws {
    try check()
    guard !sealed, source.count >= 2 else { throw Failure.incomplete }
    sealed = true
  }

  struct Manifest: Codable, Sendable {
    let version, width, height, denominator: Int
    let layout: String
    let directUS, decodedUS: [Int64]
    let dropped, skipped, gaps, movieBytes: Int
  }

  /// No publicar un archivo hasta que exista la comparación sincronizada
  /// completa. El pie incluye el tamaño del JSON y el SHA-256 de todo lo previo.
  func finalize(_ report: CaptureLab.Report) throws {
    try check()
    guard sealed, !complete, source.count == report.matched, source.count == decoded.count else {
      throw Failure.incomplete
    }
    let handle = try FileHandle(forReadingFrom:movie)
    defer { try? handle.close() }
    var count = 0
    while let data = try handle.read(upToCount:1_048_576), !data.isEmpty {
      count += data.count
      guard count <= Self.maxMovie else { throw Failure.size }
      try append(data)
    }
    guard count > 0 else { throw Failure.incomplete }
    let manifest = Manifest(version:1,width:Self.width,height:Self.height,denominator:225,
      layout:"RGB16LE",directUS:source,decodedUS:decoded,dropped:report.dropped,
      skipped:report.skipped,gaps:report.gaps,movieBytes:count)
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.sortedKeys]
    let data = try encoder.encode(manifest)
    guard data.count < 65536 else { throw Failure.size }
    try append(data)
    var length = UInt32(data.count).littleEndian
    try append(withUnsafeBytes(of:&length) { Data($0) })
    try check()
    try writer.write(contentsOf:Data(checksum.finalize()))
    try writer.synchronize()
    try writer.close()
    try check()
    try FileManager.default.moveItem(at:partial,to:url)
    complete = true
  }
}

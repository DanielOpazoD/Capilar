import AVFoundation
import Foundation
import VideoToolbox

/// Registro instrumental de zonas fijas en vertical. No determina identidad
/// anatómica, retirada, reposo ni T90. Ningún archivo de vídeo en esta vía.
enum RegionalCapture {
  enum Failure: Error { case image, codec(OSStatus), incomplete, timing, overloaded, missingImage, closed }
  static func check(_ status: OSStatus) throws {
    guard status == noErr else { throw Failure.codec(status) }
  }

  // Unidades de ancho de imagen respecto al centro de la guía. El eje Y
  // crece hacia la base del dedo. La previsualización usa esta misma geometría.
  struct Region: Codable, Sendable {
    let name: String
    let dx, dy: Double
  }
  static let regions = [
    Region(name:"center", dx:0, dy:0),
    Region(name:"topLeft", dx:-0.056, dy:-0.056),
    Region(name:"topRight", dx:0.056, dy:-0.056),
    Region(name:"bottomLeft", dx:-0.056, dy:0.056),
    Region(name:"bottomRight", dx:0.056, dy:0.056),
    Region(name:"near", dx:0, dy:0.20),
    Region(name:"far", dx:0, dy:0.36)
  ]
  // Baliza del banco óptico, alineada con el centro para compartir su fila.
  static let beacon = Region(name:"beacon", dx:-0.32, dy:0)
  static let halfSide = 0.018
  static let maximum = 1200

  struct Settings: Codable, Sendable {
    // Lectura del dispositivo al procesar el búfer, no metadatos de sensor.
    let exposureSeconds, iso, redGain, greenGain, blueGain, lens: Double
    let exposureLocked, focusLocked, whiteBalanceLocked: Bool
    var locked: Bool { exposureLocked && focusLocked && whiteBalanceLocked }
  }

  struct Color: Codable, Sendable {
    let r, g, b: Double
    let redHigh, greenHigh, greenLow: Int
    func usable(_ pixels: Int) -> Bool {
      g.isFinite && g > 0 && 20*(greenHigh+greenLow) < pixels
    }
  }

  struct Frame: Codable, Sendable {
    let us: Int64
    let colors: [Color]
    let settings: Settings?

    var beaconGreen: Double? = nil
    // Solo banco 271. La media completa y el orden de las zonas no cambian.
    // Un valor nulo dentro de la lista señala recorte en el núcleo o borde.
    var coreGreen: [Double?]? = nil

    static func sample(_ buffer: CVPixelBuffer, at us: Int64,
                       settings: Settings? = nil, sync: Bool = false,
                       compareCore: Bool = false) throws -> Frame {
      let w = CVPixelBufferGetWidth(buffer), h = CVPixelBufferGetHeight(buffer)
      guard w >= 128, h > w, CVPixelBufferGetPixelFormatType(buffer) == kCVPixelFormatType_32BGRA,
            CVPixelBufferLockBaseAddress(buffer, .readOnly) == kCVReturnSuccess else { throw Failure.image }
      defer { CVPixelBufferUnlockBaseAddress(buffer, .readOnly) }
      let stride = CVPixelBufferGetBytesPerRow(buffer)
      guard stride >= 4*w,
            let p = CVPixelBufferGetBaseAddress(buffer)?.assumingMemoryBound(to:UInt8.self)
      else { throw Failure.image }
      let radius = Int(Double(w)*halfSide)
      let n = Double((2*radius+1)*(2*radius+1))
      var values: [Color] = []
      for region in (sync ? regions + [beacon] : regions) {
        let x = w/2 + Int((Double(w)*region.dx).rounded())
        let y = h/2 + Int((Double(w)*region.dy).rounded())
        guard x-radius >= 0, y-radius >= 0, x+radius < w, y+radius < h else { throw Failure.image }
        var r = 0, g = 0, b = 0, redHigh = 0, high = 0, low = 0
        for row in (y-radius)...(y+radius) {
          var pixel = p.advanced(by:row*stride+4*(x-radius))
          for _ in 0...2*radius {
            b += Int(pixel[0])
            g += Int(pixel[1])
            r += Int(pixel[2])
            if pixel[2] >= 254 { redHigh += 1 }
            if pixel[1] >= 254 { high += 1 }
            if pixel[1] <= 1 { low += 1 }
            pixel += 4
          }
        }
        values.append(Color(r:Double(r)/n, g:Double(g)/n, b:Double(b)/n,
                            redHigh:redHigh, greenHigh:high, greenLow:low))
      }
      let mark = sync ? values.removeLast().g : nil
      var frame = Frame(us:us,colors:values,settings:settings,beaconGreen:mark)
      if sync && compareCore {
        let half = radius/3
        let count = (2*half+1)*(2*half+1)
        frame.coreGreen = zip(regions,values).map { region, color -> Double? in
          let x = w/2 + Int((Double(w)*region.dx).rounded())
          let y = h/2 + Int((Double(w)*region.dy).rounded())
          var sum = 0, clipped = 0
          for row in (y-half)...(y+half) {
            var pixel = p.advanced(by:row*stride+4*(x-half))
            for _ in 0...2*half {
              let g = Int(pixel[1])
              sum += g
              if g <= 1 || g >= 254 { clipped += 1 }
              pixel += 4
            }
          }
          let border = color.greenLow+color.greenHigh-clipped
          guard 20*clipped<count, 20*border<Int(n)-count else { return nil }
          return Double(sum)/Double(count)
        }
      }
      return frame
    }
  }

  struct Loss: Codable, Sendable {
    let fromUS, toUS: Int64
    let direct, decoded: Double
    var attenuation: Double { abs(direct) - (direct < 0 ? -decoded : decoded) }
  }

  struct Statistics: Codable, Sendable {
    let reference: String
    var valid = 0, windows = 0, informative = 0, weakened = 0, reversed = 0
    var meanAbsoluteError: Double?
    var worst: Loss?
  }

  struct Report: Codable, Sendable {
    let version, width, height, bitrate, pixelsPerRegion: Int
    let regions: [Region]
    let direct, decoded: [Frame]
    let cameraDrops, gaps, unlocked, redWarnings: Int
    let maximumOffsetUS: Int64
    let near, far: Statistics
  }

  // Este tipo carece de una secuencia decodificada. Es incompatible con
  // Report y por diseño no puede intervenir en una comparación de color.
  struct Unpaired: Codable, Sendable {
    let schema: String
    let width, height, cameraDrops: Int
    let regions: [Region]
    let direct: [Frame]
  }
  enum Completion: Sendable {
    case paired(Report)
    case directOnly(Unpaired)
  }

  static func resolveStudy(_ direct:[Frame], width:Int, height:Int, drops:Int,
                           complete:() throws -> Report) throws -> Completion {
    do { return .paired(try complete()) }
    catch let error as Failure {
      guard (2...maximum).contains(direct.count), direct.first?.us==0,
            direct.allSatisfy({ $0.beaconGreen != nil && $0.colors.count == 7 &&
                               $0.coreGreen?.count == 7 }),
            zip(direct,direct.dropFirst()).allSatisfy({ $0.us < $1.us }) else { throw error }
      if case .closed = error { throw error }
      return .directOnly(Unpaired(schema:"capilar-direct-only-271",width:width,height:height,
                                  cameraDrops:drops,regions:regions,direct:direct))
    }
  }

  // Señal diferencial de verde. La mediana exige las cinco zonas centrales
  // utilizables para no cambiar de soporte por causa del propio códec.
  static func contrast(_ frame: Frame, reference: Int, pixels: Int) -> Double? {
    let zones = frame.colors.prefix(5)
    let ref = frame.colors[reference]
    guard ref.usable(pixels), zones.allSatisfy({ $0.usable(pixels) }) else { return nil }
    let median = zones.map(\.g).sorted()[2]
    return 2.2*log(median/ref.g)
  }

  // Contrastes locales sin usar un testigo como sustituto del otro.
  enum Spatial: String {
    case centerRing, nearFar

    func contrast(_ frame: Frame, pixels: Int) -> Double? {
      guard frame.colors.count == 7 else { return nil }
      let c = frame.colors
      switch self {
      case .centerRing:
        guard c[0...4].allSatisfy({ $0.usable(pixels) }) else { return nil }
        let ring = c[1...4].map(\.g).sorted()
        return 2.2*log(c[0].g / ((ring[1]+ring[2])/2))
      case .nearFar:
        guard c[5].usable(pixels), c[6].usable(pixels) else { return nil }
        return 2.2*log(c[5].g/c[6].g)
      }
    }

    func analyze(_ report: Report) -> Statistics {
      RegionalCapture.analyze(report.direct, report.decoded, pixels:report.pixelsPerRegion,
                              reference:5, spatial:self)
    }
  }

  static func analyze(_ direct: [Frame], _ decoded: [Frame], pixels: Int,
                      reference: Int, spatial: Spatial? = nil) -> Statistics {
    var stats = Statistics(reference:spatial?.rawValue ?? regions[reference].name)
    func read(_ frame:Frame) -> Double? {
      if let spatial { return spatial.contrast(frame,pixels:pixels) }
      return contrast(frame,reference:reference,pixels:pixels)
    }
    var error = 0.0, start = 0
    var history: [(Double,Double)] = []
    for (k,pair) in zip(direct,decoded).enumerated() {
      let (a,b) = pair
      if k > 0 && (a.us-direct[k-1].us > 50_000 || b.us-decoded[k-1].us > 50_000) {
        start = k
      }
      guard let u = read(a), let v = read(b) else {
        start = k+1
        history.append((0,0))
        continue
      }
      history.append((u,v))
      stats.valid += 1
      error += abs(u-v)
      // Una diferencia temporal cancela un sesgo de color constante. No
      // atravesar discontinuidades, saturación ni zonas a negro.
      while start < k && a.us-direct[start].us > 275_000 { start += 1 }
      while start < k && abs(a.us-direct[start+1].us-250_000) < abs(a.us-direct[start].us-250_000) {
        start += 1
      }
      guard start < k, abs(a.us-direct[start].us-250_000) <= 25_000 else { continue }
      stats.windows += 1
      let du = u-history[start].0, dv = v-history[start].1
      guard abs(du) >= 0.010 else { continue }
      stats.informative += 1
      if du*dv < 0 { stats.reversed += 1 }
      let event = Loss(fromUS:direct[start].us,toUS:a.us,direct:du,decoded:dv)
      if event.attenuation >= 0.25*abs(du) {
        stats.weakened += 1
        if event.attenuation > (stats.worst?.attenuation ?? 0) { stats.worst = event }
      }
    }
    if stats.valid > 0 { stats.meanAbsoluteError = error/Double(stats.valid) }
    return stats
  }

  static func compare(_ direct: [Frame], _ decoded: [Frame], width: Int, height: Int,
                      bitrate: Int, drops: Int) throws -> Report {
    guard direct.count == decoded.count, (2...maximum).contains(direct.count),
          width >= 128, height > width else { throw Failure.incomplete }
    let side = 2*Int(Double(width)*halfSide)+1
    let pixels = side*side
    var lastA: Int64 = -1, lastB: Int64 = -1, worst: Int64 = 0
    var gaps = 0, red = 0
    for (a,b) in zip(direct,decoded) {
      guard a.colors.count == regions.count, b.colors.count == regions.count else { throw Failure.image }
      guard a.us > lastA, b.us > lastB, a.us < 40_000_000, b.us < 40_005_000,
            abs(a.us-b.us) <= 4_000 else { throw Failure.timing }
      if lastA >= 0 && (a.us-lastA > 50_000 || b.us-lastB > 50_000) { gaps += 1 }
      if a.colors.prefix(5).contains(where:{ 10*$0.redHigh >= pixels }) { red += 1 }
      worst = max(worst,abs(a.us-b.us))
      lastA = a.us
      lastB = b.us
    }
    return Report(version:256,width:width,height:height,bitrate:bitrate,pixelsPerRegion:pixels,
                  regions:regions,direct:direct,decoded:decoded,cameraDrops:drops,gaps:gaps,
                  unlocked:direct.filter { $0.settings?.locked != true }.count,
                  redWarnings:red,maximumOffsetUS:worst,
                  near:analyze(direct,decoded,pixels:pixels,reference:5),
                  far:analyze(direct,decoded,pixels:pixels,reference:6))
  }
}

extension RegionalCapture {
  /// Los callbacks de VideoToolbox entregan búferes en memoria. Solo las
  /// medias regionales sobreviven al procesamiento de cada imagen.
  private final class Decoder: @unchecked Sendable {
    private let queue = DispatchQueue(label:"Capilar.H264.Regional")
    private let slots = DispatchSemaphore(value:20)
    private var decoder: VTDecompressionSession?
    private let lock = NSLock()
    private var frames: [Frame] = []
    private var error: Error?
    let width, height: Int

    let sync, compareCore: Bool
    init(width:Int,height:Int,sync:Bool,compareCore:Bool) {
      self.compareCore = compareCore
      self.width = width
      self.height = height
      self.sync = sync
    }

    private func store(_ result: Result<Frame,Error>) {
      lock.lock()
      defer { lock.unlock() }
      switch result {
      case .success(let frame): frames.append(frame)
      case .failure(let failure): if error == nil { error = failure }
      }
    }

    func enqueue(_ status: OSStatus, _ sample: CMSampleBuffer?) {
      guard status == noErr, let sample else {
        store(.failure(status == noErr ? Failure.missingImage : Failure.codec(status)))
        return
      }
      guard slots.wait(timeout:.now()) == .success else {
        store(.failure(Failure.overloaded))
        return
      }
      queue.async { [self] in
        defer { slots.signal() }
        do { try decode(sample) } catch { store(.failure(error)) }
      }
    }

    private func decode(_ sample: CMSampleBuffer) throws {
      if decoder == nil {
        guard let format = CMSampleBufferGetFormatDescription(sample) else { throw Failure.image }
        let attributes = [kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA]
        try check(VTDecompressionSessionCreate(allocator:nil, formatDescription:format,
          decoderSpecification:nil,imageBufferAttributes:attributes as CFDictionary,
          outputCallback:nil,decompressionSessionOut:&decoder))
      }
      guard let decoder else { throw Failure.incomplete }
      try check(VTDecompressionSessionDecodeFrame(decoder, sampleBuffer:sample,
        flags:[],infoFlagsOut:nil,outputHandler:{ [weak self] status, _, buffer, pts, _ in
          guard let self else { return }
          self.store(Result {
            try check(status)
            guard let buffer, CVPixelBufferGetWidth(buffer) == self.width,
                  CVPixelBufferGetHeight(buffer) == self.height else { throw Failure.image }
            return try Frame.sample(buffer,at:stamp(pts),sync:self.sync,compareCore:self.compareCore)
          })
        }))
    }

    func finish() throws -> [Frame] {
      try queue.sync {
        if let decoder {
          defer { VTDecompressionSessionInvalidate(decoder); self.decoder = nil }
          try check(VTDecompressionSessionFinishDelayedFrames(decoder))
          try check(VTDecompressionSessionWaitForAsynchronousFrames(decoder))
        }
      }
      lock.lock()
      defer { lock.unlock() }
      if let error { throw error }
      return frames.sorted { $0.us < $1.us }
    }

    deinit { if let decoder { VTDecompressionSessionInvalidate(decoder) } }
  }

  static func stamp(_ time: CMTime) throws -> Int64 {
    guard time.isNumeric, time.seconds >= 0, time.seconds < 40.005 else { throw Failure.timing }
    return Int64((time.seconds*1_000_000).rounded())
  }

  /// Crear, alimentar y finalizar desde la cola serial de Recorder.
  final class Take {
    private let width, height, bitrate: Int
    private var start: CMTime?
    private var encoder: VTCompressionSession?
    private let sink: Decoder
    private var direct: [Frame] = []
    private var drops = 0
    private var encoderError: Failure?
    var count: Int { direct.count }

    init(width:Int = 1080, height:Int = 1920, bitrate:Int = 12_000_000, sync: Bool = false,
         compareCore: Bool = false) throws {
      guard (128...2160).contains(width), height > width, height <= 3840,
            width % 2 == 0, height % 2 == 0, bitrate > 0 else { throw Failure.image }
      self.width = width
      self.height = height
      self.bitrate = bitrate
      sink = Decoder(width:width,height:height,sync:sync,compareCore:compareCore)
      let attributes = [kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA]
      try check(VTCompressionSessionCreate(allocator:nil,width:Int32(width),height:Int32(height),
        codecType:kCMVideoCodecType_H264,encoderSpecification:nil,
        imageBufferAttributes:attributes as CFDictionary,compressedDataAllocator:nil,
        outputCallback:nil,refcon:nil,compressionSessionOut:&encoder))
      guard let encoder else { throw Failure.incomplete }
      try check(VTSessionSetProperty(encoder,key:kVTCompressionPropertyKey_RealTime,value:kCFBooleanTrue))
      try check(VTSessionSetProperty(encoder,key:kVTCompressionPropertyKey_AllowFrameReordering,value:kCFBooleanFalse))
      try check(VTSessionSetProperty(encoder,key:kVTCompressionPropertyKey_ExpectedFrameRate,value:30 as NSNumber))
      try check(VTSessionSetProperty(encoder,key:kVTCompressionPropertyKey_AverageBitRate,value:bitrate as NSNumber))
      try check(VTCompressionSessionPrepareToEncodeFrames(encoder))
    }

    func noteDrop() { drops += 1 }

    /// false indica el tope de duración o de cuadros.
    func push(_ sample: CMSampleBuffer, settings: Settings? = nil) throws -> Bool {
      guard let encoder else { throw Failure.closed }
      let pts = CMSampleBufferGetPresentationTimeStamp(sample)
      guard pts.isNumeric else { throw Failure.timing }
      let relative = CMTimeSubtract(pts,start ?? pts)
      guard relative.isNumeric else { throw Failure.timing }
      if count >= maximum || relative.seconds >= 40 { return false }
      let us = try stamp(relative)
      guard us > (direct.last?.us ?? -1) else { throw Failure.timing }
      guard let frame = CMSampleBufferGetImageBuffer(sample),
            CVPixelBufferGetWidth(frame) == width, CVPixelBufferGetHeight(frame) == height else {
        throw Failure.image
      }
      let source = try Frame.sample(frame,at:us,settings:settings,sync:sink.sync,
                                    compareCore:sink.compareCore)
      if encoderError == nil {
        let status = VTCompressionSessionEncodeFrame(encoder,imageBuffer:frame,
          presentationTimeStamp:relative,duration:CMTime(value:1,timescale:30),
          frameProperties:nil,infoFlagsOut:nil,outputHandler:{ [sink] status, _, encoded in
            sink.enqueue(status,encoded)
          })
        if status != noErr {
          guard sink.sync && sink.compareCore else { throw Failure.codec(status) }
          // Solo el banco óptico puede completar una serie exclusivamente directa.
          encoderError = .codec(status)
        }
      }
      if start == nil { start = pts }
      direct.append(source)
      return true
    }

    func finish() throws -> Report {
      guard let encoder else { throw Failure.closed }
      defer { cancel() }
      if let encoderError { throw encoderError }
      try check(VTCompressionSessionCompleteFrames(encoder,untilPresentationTimeStamp:.invalid))
      let decoded = try sink.finish()
      return try compare(direct,decoded,width:width,height:height,bitrate:bitrate,drops:drops)
    }

    func finishForStudy() throws -> Completion {
      guard encoder != nil else { throw Failure.closed }
      guard sink.sync && sink.compareCore else { return .paired(try finish()) }
      return try resolveStudy(direct,width:width,height:height,drops:drops) { try finish() }
    }

    func cancel() {
      if let encoder { VTCompressionSessionInvalidate(encoder) }
      encoder = nil
    }

    deinit { cancel() }
  }
}

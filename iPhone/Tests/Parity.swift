import Foundation
import CryptoKit
#if os(iOS)
import XCTest
@testable import Capilar
#endif

enum Parity {
  struct Fixture {
    let name: String
    let width, height, count: Int
    let hash: String
    let onset, time: Double?
    let interval: String?
    let point: Bool
    init(_ name: String,_ width: Int,_ height: Int,_ count: Int,_ hash: String,
         _ onset: Double?,_ time: Double?,_ interval: String?,_ point: Bool) {
      self.name = name; self.width = width; self.height = height; self.count = count
      self.hash = hash; self.onset = onset; self.time = time; self.interval = interval; self.point = point
    }
  }
  // Referencias de Mac 815fa6f. El último control tiene un falso positivo.
  static let cases = [
    Fixture("Ejemplo",162,288,527,"cb8d9cca142f7bb267d3bcadbc92ede58f339306c706657cd1015c3c2a02b1b4",
            2.566666666666667,1.382753338497523,"1,05–1,62 s",true),
    Fixture("Pulpejo",162,288,171,"bb4d45b9db517f06850ba01c815ea8d71d7b1fece8ff60f4bb837bfcb0324531",
            3.16,1.7773296224657935,"1,58–2,07 s",false),
    Fixture("Lento",144,256,1126,"f28891344a5a568a3cfd252ca214a5fef7465d2539d15925c8a1ded70aac6c65",
            4.472222222222222,6.571711512807055,"4,13–9,09 s",false),
    Fixture("Patron",320,200,231,"552ae92b6e823cab5c6cc56ee8833aafa0b6fa36a48f0a5c1513762513356bc3",
            nil,nil,nil,false),
    Fixture("Destello",162,288,421,"34eede50e14ffc90d5a4c92e0a3b2966848cae79622b89b29d2eadf0038ff177",
            2.90,2.0622671229544305,"1,80–2,41 s",true)
  ]

  static func check(_ test: Bool, _ label: String) throws {
    if !test { throw Problem("Diferencia con la referencia en " + label) }
  }
  static func log(_ message: String) {
    FileHandle.standardError.write(Data((message + "\n").utf8))
  }
  static func file(_ f: Fixture,_ bundle: Bundle) throws -> URL {
    if f.name == "Ejemplo" { return try PhoneMovie.sample().url }
    guard let url = bundle.url(forResource:f.name,withExtension:"mp4") else {
      throw Problem("Falta el control " + f.name)
    }
    return url
  }

  static func digest(_ frames: [PixelFrame]) -> String {
    var sha = SHA256()
    for frame in frames { sha.update(data:Data(frame.bytes)) }
    return sha.finalize().map { String(format:"%02x",$0) }.joined()
  }

  static func reference(_ f: Fixture, _ bundle: Bundle) throws -> [PixelFrame] {
    guard let url = bundle.url(forResource:f.name,withExtension:"lzfse",subdirectory:"RGB") else {
      throw Problem("Falta la prueba RGB " + f.name)
    }
    let data = try NSData(contentsOf:url).decompressed(using:.lzfse) as Data
    let n = f.width*f.height*3
    try check(data.count == n*f.count, "tamaño RGB")
    let frames = (0..<f.count).map { i in
      PixelFrame(bytes:Array(data[(i*n)..<((i+1)*n)]),width:f.width,height:f.height)
    }
    try check(digest(frames) == f.hash, "integridad de " + f.name)
    return frames
  }

  static func frames(_ url: URL,_ clip: Clip) throws -> [PixelFrame] {
    if let palm = clip.palm { return palm.frames }
    return try Footage.decode(url,clip,from:0,seconds:clip.time.last!+0.02,palmar:true).frames
  }

  /// La comparación numérica sigue exigiendo <5 ms y las mismas centésimas.
  /// Se informa por separado si el descodificador entregó otros píxeles.
  static func verify(_ f: Fixture,_ bundle: Bundle, fixed: Bool) throws -> Bool {
    let source = try file(f,bundle)
    let clip = try Reader.read(source,preparingPulp:true)
    try check(clip.time.count == f.count, "cantidad de cuadros " + f.name)
    let pixels = try fixed ? reference(f,bundle) : frames(source,clip)
    let hash = digest(pixels)
    let prefix = "Paridad \(fixed ? "RGB" : "MP4") \(f.name) \(hash.prefix(16))"
    let reading: PhoneReading
    do {
      if fixed {
        let frozen = Clip(time:clip.time,traces:[],aspect:clip.aspect,offset:clip.offset,
                          palm:PalmFrames(url:source,frames:pixels))
        reading = try PhoneReading.evaluate(frozen,url:source,hdr:false)
      } else {
        reading = try PhoneReading.analyze(source)
      }
    } catch let e as Problem where f.time == nil && e.message.contains("punta estable") {
      log(prefix + " abstención correcta")
      return true
    }
    guard let t = f.time, let onset = f.onset else { throw Problem("Cambio en la abstención") }
    let m = reading.measurement
    if fixed {
      try check(SourceRisk.bundled != nil, "modelo de revisión experimental")
      try check(SourceRisk.crossingModel != nil, "modelo de concordancia del cruce")
      let selected = f.name == "Ejemplo" || f.name == "Lento"
      try check(m.halfSecondCandidate == selected, "comparación sin modificar el resultado en " + f.name)
    }
    let delta = m.clockDuration - t
    log("\(prefix) retirada=\(m.clockStart) T90=\(m.clockDuration) delta=\(delta) intervalo=\(reading.interval) cifra=\(reading.seconds != nil)")
    try check(reading.quality.reportPoint == f.point, "categoría del motor de " + f.name)
    if f.name != "Destello" {
      let visible = try reading.forPresentation()
      try check((visible.seconds != nil) == f.point, "presentación en iPhone de " + f.name)
    }
    try check(abs(m.clockStart-onset) < 0.005,"retirada de " + f.name)
    try check(m.box(at:m.release) != nil,"pulpejo")
    try check(abs(reading.videoTime(m.end).seconds-m.end-clip.offset) < 0.0001,"reloj")
    switch f.name {
    case "Ejemplo":
      try check(reading.quality.state == .stable,"meseta")
      let csv = reading.csv(simulation:true).split(separator:"\n")
      try check(csv.count == m.t.count+1,"cuadros del CSV")
      try check(csv.allSatisfy { $0.split(separator:",",omittingEmptySubsequences:false).count == 138 },"columnas")
      try check(csv[1].hasSuffix(",automatico,1"),"simulación")
      try check(reading.csv(simulation:false).contains(",automatico,0\n"),"medición")
    case "Pulpejo":
      try check(reading.quality.state == .changing && reading.quality.limitations.contains(.duration),"meseta pendiente")
    case "Lento":
      try check(reading.quality.limitations.contains(.repeated),"color repetido")
      if fixed { try check(m.pointSupport?.reason == "color_repetido","comparación de investigación") }
    case "Destello":
      let both = reading.quality.glareWarning && m.colorEstimate?.light == true
      log("\(prefix) zonas=\(reading.quality.glareVotes ?? -1) modelo=\(m.colorEstimate?.light == true) compensación=\(m.pulp?.gains != nil) veto=\(reading.rejectReflection)")
      if fixed || hash == f.hash {
        try check(both && reading.warnings.first?.contains("falsa") == true, "doble aviso con los mismos píxeles")
      } else if !both {
        log("::warning::Cambió el doble aviso del motor con el decodificador de MP4.")
      }
      var blocked = false
      do { _ = try reading.forPresentation() }
      catch let e as Problem where e.message.contains("reflejo") { blocked = true }
      try check(blocked && reading.seconds == nil && reading.csv(simulation:true).isEmpty,
                "bloqueo de la lectura falsa y su CSV")
    default: break
    }
    let match = abs(delta) < 0.005 && PhoneReading.format(t) == PhoneReading.format(m.clockDuration)
      && reading.interval == f.interval
    if fixed || hash == f.hash { try check(match,"centésimas sobre los mismos píxeles en " + f.name) }
    if !match { log("::warning::Falla la equivalencia numérica MP4 en " + f.name + ". Cambió el RGB.") }
    return match
  }

  static func run(_ fixtures: Bundle, fixed: Bool) throws -> Int {
    var differences = 0
    for f in cases {
      if try !autoreleasepool(invoking: { try verify(f,fixtures,fixed:fixed) }) { differences += 1 }
    }
    log("Paridad \(fixed ? "RGB" : "MP4") · discrepancias numéricas \(differences) de \(cases.count)")
    return differences
  }

  static func localSupport() throws {
    let t = (0...40).map { Double($0)/20 }
    let good = t.map { 0.10 + (1-$0)*0.1 }
    let late = t.map { 0.10 + (1.3-$0)*0.1 }
    let mixed = [good,good,good,late]
    func evaluate(_ z:[[Double]], frozen: ClosedRange<Double>? = nil) -> CrossingEvidence? {
      let pixels = t.map { x in
        let value = frozen.map { $0.contains(x) ? $0.lowerBound : x } ?? x
        return RGB(r:100 + value,g:80,b:70)
      }
      return CrossingEvidence.evaluate(t,z,Array(repeating:pixels,count:4),at:1)
    }
    let three = evaluate(mixed)
    try check(three?.zones == 3 && three?.supported == true,"Tres zonas coinciden")
    let two = evaluate([good,good,late,late])
    try check(two?.zones == 2 && two?.supported == false,"Dos zonas tardías")
    for pause in [0.8...1.0,1.0...1.15] {
      let result = evaluate(mixed,frozen:pause)
      try check(result?.zones == 3 && result?.changesOnBothSides == false,"Pausa junto al cruce")
    }
    try check(evaluate(mixed,frozen:0.05...0.40)?.supported == true,"Pausa distante")
    try check(evaluate([good,good,good,[]]) == nil,"Faltan muestras de una zona")
  }

  static func followUpMessage() throws {
    let short=PhoneReading.followUpMessage(observed:1.82,needed:3.57)
    try check(short.contains("1,82 s") && short.contains("3,57 s"),"Duración de la observación")
    for needed in [Double.nan,0,1.821] {
      try check(!PhoneReading.followUpMessage(observed:1.82,needed:needed).contains("Solo hay"),
                "El aviso requiere una diferencia visible")
    }
  }

  static func consensus() throws {
    let t=(0...40).map {Double($0)/20}
    func signal(_ t:Double) -> Double { 0.10 + (1-t)*0.1 }
    let z=t.map(signal)
    let late=t.map{signal($0-0.30)}
    let flat=t.map{0.10+(1-$0)*0.002}
    func colors(_ amplitude:Double, _ hold:ClosedRange<Double>) -> [RGB] {
      t.map { x in
        let v=signal(hold.contains(x) ? hold.lowerBound : x)
        return RGB(r:140,g:100+amplitude*v,b:80)
      }
    }
    let ok=[12.0,21,32,40].map{colors($0,0.90...1.05)}
    try check(LocalConsensus.agrees(t,[z,z,z,late],ok,at:1),"Consenso con contraste desigual")
    try check(!LocalConsensus.agrees(t,[z,z,late,late],ok,at:1),"Dos cruces tardíos")
    try check(!LocalConsensus.agrees(t,[z,z,flat,flat],ok,at:1),"Dos curvas planas")
    let gap=colors(15,0.75...1.25)
    try check(!LocalConsensus.agrees(t,[z,z,z,z],[gap,gap,ok[2],ok[3]],at:1),"Dos zonas congeladas")
    var jump=t
    jump[20]=1.07
    try check(!LocalConsensus.agrees(jump,[z,z,z,z],ok,at:1),"Salto en el reloj")
    try check(!LocalConsensus.agrees(t,[z,z,z,z],[],at:1),"Faltan colores")
  }

  static func pixelMapping() throws {
    let size = CGSize(width: 18, height: 6)
    var plain = FrameMapper(sz: size, orient: .identity, w: 18, h: 6)
    var mirror = FrameMapper(sz: size, orient: CGAffineTransform(scaleX: -1, y: 1), w: 18, h: 6)
    // Alternar el paso de fila, la escala y alfa. Incluir relleno al final de cada fila.
    for (scale, row) in [(1, 80), (1, 72), (2, 160), (1, 80)] {
      var bgra = [UInt8](repeating: 254, count: 6 * scale * row)
      var expected = [UInt8](), flipped = [UInt8]()
      for y in 0..<6 {
        for x in 0..<18 {
          let source = (y * scale + scale / 2) * row + 4 * (x * scale + scale / 2)
          bgra[source] = UInt8(y)
          bgra[source + 1] = UInt8(x + y)
          bgra[source + 2] = UInt8(x)
          bgra[source + 3] = UInt8(x % 2 * 255)
          expected += [UInt8(x), UInt8(x + y), UInt8(y)]
          flipped += [UInt8(17 - x), UInt8(17 - x + y), UInt8(y)]
        }
      }
      try bgra.withUnsafeBufferPointer { pixels in
        let a = plain.frame(pixels.baseAddress!, row: row, width: 18 * scale, height: 6 * scale)
        let b = mirror.frame(pixels.baseAddress!, row: row, width: 18 * scale, height: 6 * scale)
        try check(a.bytes == expected && b.bytes == flipped, "canales y orientación de RGB")
      }
    }
  }

  static func temporaryFiles() throws {
    let source = try PhoneMovie.sample().url
    let copy = try PhoneMovie.copy(source,from:.files)
    try check(try Data(contentsOf:copy.url) == Data(contentsOf:source),"copia sin recompresión")
    let removed = try autoreleasepool { try PhoneMovie.copy(source,from:.photos).url }
    try check(!FileManager.default.fileExists(atPath:removed.path),"borrado temporal")
    try check(FileManager.default.fileExists(atPath:source.path),"conservar original")
  }
}

#if os(iOS)
final class PhoneParityTests: XCTestCase {
  func testFollowUpMessage() throws { try Parity.followUpMessage() }
  func testLocalConsensus() throws { try Parity.consensus() }
  func testCrossingSupport() throws { try Parity.localSupport() }
  func testPixelMapping() throws { try Parity.pixelMapping() }
  func testRGB() throws { XCTAssertEqual(try Parity.run(Bundle(for:Self.self),fixed:true),0) }
  func testVideoDecisions() throws {
    let differences = try Parity.run(Bundle(for:Self.self),fixed:false)
    if differences > 0 {
      XCTExpectFailure("Diferencias de color del decodificador documentadas en iPhone/README.md") {
        XCTAssertEqual(differences,0,"Criterio de equivalencia entre equipos incumplido")
      }
    }
  }
  func testFilesAndPrivacy() throws {
    try Parity.temporaryFiles()
    XCTAssertNotNil(Bundle.main.object(forInfoDictionaryKey:"NSCameraUsageDescription"))
    XCTAssertNil(Bundle.main.object(forInfoDictionaryKey:"NSMicrophoneUsageDescription"))
  }
}
#else
@main enum Reference {
  static func main() throws {
    try Parity.followUpMessage()
    try Parity.consensus()
    try Parity.localSupport()
    try Parity.pixelMapping()
    try Parity.temporaryFiles()
    _ = try Parity.run(Bundle.main,fixed:true)
    let failures = try Parity.run(Bundle.main,fixed:false)
    if failures > 0 && !CommandLine.arguments.contains("--informar-decodificacion") {
      throw Problem("Incumplido el criterio entre equipos para MP4.")
    }
  }
}
#endif

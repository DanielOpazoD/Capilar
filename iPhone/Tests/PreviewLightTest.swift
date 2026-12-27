import AVFoundation
import Foundation

#if os(iOS)
import XCTest
@testable import Capilar
#endif

enum LightChecks {
  typealias Advice = PreviewLight.Advice
  typealias Sample = PreviewLight.Sample
  typealias RGB = SIMD3<UInt8>

  struct Failure: Error { let description: String }

  static func image(_ w: Int = 221, _ h: Int = 314, format: OSType = kCVPixelFormatType_32BGRA,
                    paint: (Int, Int) -> RGB) throws -> CVPixelBuffer {
    var ref: CVPixelBuffer?
    guard CVPixelBufferCreate(nil, w, h, format,
                              [kCVPixelBufferBytesPerRowAlignmentKey:256] as CFDictionary,
                              &ref) == kCVReturnSuccess, let buffer = ref,
          CVPixelBufferLockBaseAddress(buffer, []) == kCVReturnSuccess else {
      throw Failure(description:"buffer")
    }
    defer { CVPixelBufferUnlockBaseAddress(buffer, []) }
    let bytes = CVPixelBufferGetBaseAddress(buffer)!.assumingMemoryBound(to: UInt8.self)
    for y in 0..<h {
      for x in 0..<w {
        let pixel = bytes + y * CVPixelBufferGetBytesPerRow(buffer) + x * 4
        let color = paint(x-w/2, y-h/2)
        pixel[0] = color.z
        pixel[1] = color.y
        pixel[2] = color.x
        pixel[3] = 255
      }
    }
    return buffer
  }

  static func pattern(_ x: Int, _ y: Int) -> RGB {
    let offset = UInt8(abs(x+y) % 23)
    return RGB(167 + offset, 114 + offset, 90 + offset)
  }

  static func run() throws -> [String] {
    var passed = [String]()
    func require(_ name: String, _ condition: Bool) throws {
      guard condition else { throw Failure(description:name) }
      passed.append(name)
    }
    func last(_ series: [Sample]) -> Advice? {
      var guide = PreviewLight()
      var final: Advice?
      for (i,frame) in series.enumerated() {
        final = guide.observe(at:Double(i)*0.2) { frame }
      }
      return final
    }
    let quiet = try Sample.read(image(paint:pattern))!
    let red = try Sample.read(image { _,_ in RGB(250,128,103) })!
    let flat = try Sample.read(image { _,_ in RGB(170,136,120) })!
    let white = try Sample.read(image { _,_ in RGB(251,249,248) })!
    let dim = try Sample.read(image { _,_ in RGB(22,23,24) })!
    let cool = try Sample.read(image { x,y in
      let c = pattern(x,y)
      return RGB(c.x,c.y,c.z + 32)
    })!
    let blue = try Sample.read(image { _,_ in RGB(148,124,255) })!
    let off = try Sample.read(image { x,y in
      x*x + y*y > 34*34 ? RGB(repeating:255) : pattern(x,y)
    })!
    let landscape = try Sample.read(image(314,221) { x,y in
      x*x + y*y > 34*34 ? RGB(repeating:255) : pattern(x,y)
    })!
    let glint = try Sample.read(image { x,y in
      x*x + y*y < 10*10 ? RGB(repeating:255) : pattern(x,y)
    })!

    try require("espera", last([quiet,quiet,quiet,quiet]) == .waiting)
    try require("centro", last(Array(repeating: quiet,count:5)) == .quiet)
    try require("sin detalle", last(Array(repeating: flat,count:5)) == .flat)
    try require("oscuridad", last(Array(repeating: dim,count:5)) == .dark)
    try require("rojo en 250", red.nearRed == 1 && last(Array(repeating: red,count:5)) == .red)
    try require("orden de canales BGRA", blue.nearRed == 0 && red.white == 0)
    try require("brillo localizado", glint.white < 0.20 && last(Array(repeating:glint,count:5)) == .glare)
    try require("reflejo blanco", last(Array(repeating:white,count:5)) == .glare)
    try require("destello aislado", last([quiet,quiet,white,quiet,quiet]) == .quiet)
    try require("cambio cromático", last([quiet,cool,quiet,cool,quiet]) == .changing)
    try require("persistencia", last([quiet,quiet,red,red,red]) == .red)
    try require("recuperación del aviso", last([red,red,red,quiet,quiet,quiet,quiet,quiet]) == .quiet)
    try require("brillo exterior vertical", off.nearRed == 0 && off.issue == .quiet)
    try require("brillo exterior horizontal", landscape.nearRed == 0 && landscape.issue == .quiet)
    try require("tamaño inválido", try Sample.read(image(64,64,paint:pattern)) == nil)
    try require("formato inválido", try Sample.read(image(format:kCVPixelFormatType_32ARGB,paint:pattern)) == nil)
    var monitor = PreviewLight()
    var processed = 0
    for i in 0..<30 {
      _ = monitor.observe(at:Double(i)/30) { processed += 1; return quiet }
    }
    try require("coste a 30 fps", processed == 6)
    try require("sin arrastre tras pausa", monitor.observe(at:2) { red } == .waiting)
    try require("marca de tiempo no finita", monitor.observe(at:.nan) { red } == nil)
    try require("reinicio del reloj", monitor.observe(at:0) { quiet } == .waiting)
    try require("muestra no legible", monitor.observe(at:0.2) { nil } == .unavailable)
    try require("recuperación tras muestra ausente", monitor.observe(at:0.4) { quiet } == .waiting)
    func bias(_ series: [Sample], _ minEV: Float = -2, current: Float = 0) -> Float? {
      var g = PreviewLight()
      for (i, s) in series.enumerated() {
        _ = g.observe(at:Double(i) * 0.2) { s }
      }
      return g.proposedBias(current:current,minimum:minEV,maximum:2)
    }
    let hot = Array(repeating:red,count:5)
    let moderate = Sample(nearRed:0.15,white:0,dark:0,mean:red.mean,lowDetail:false)
    let lowGreen = Sample(nearRed:0.6,white:0,dark:0,mean:SIMD3(252,65,43),lowDetail:false)
    try require("margen rojo", bias(hot) == -0.5)
    try require("margen moderado", bias(Array(repeating:moderate,count:5)) == -0.33)
    try require("límite físico", bias(hot, -0.2) == -0.2 && bias(hot, 0) == nil)
    try require("sin ajuste acumulativo", bias(hot,current:-0.5) == nil)
    try require("no oscurecer verdes bajos", bias(Array(repeating:lowGreen,count:5)) == nil)
    try require("sin compensar reflejo", bias([red,white,red,red,red]) == nil)
    try require("sin arrastre de color previo", bias([red,red,red,red,quiet]) == nil)
    try require("sin corrección antes de cinco", bias(Array(hot.prefix(4))) == nil)
    try require("sin corregir movimiento", bias([red,quiet,red,red,red]) == nil)
    try require("límites inválidos", bias(hot, .nan) == nil && bias(hot, 1) == nil)
    return passed
  }
}

#if os(iOS)
final class PreviewLightTests: XCTestCase {
  func testSignals() throws { _ = try LightChecks.run() }
}
#else
@main enum TestLight {
  static func main() throws {
    let passed = try LightChecks.run()
    print("Comprobaciones superadas · \(passed.count)")
    for name in passed { print("✓ \(name)") }
  }
}
#endif

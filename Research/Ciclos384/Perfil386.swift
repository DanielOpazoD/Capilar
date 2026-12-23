import Foundation

/// Prototipo de memoria temporal para diferencias R−G de 13 zonas ya seguidas.
/// No graba fotogramas ni mide el T90. El usuario tendría que consentir toda exportación.
struct Perfil386 {
  enum Invalid: Error { case time, region, configuration }
  // Registro fijo de 30 bytes. PTS relativo de 32 bits en µs y 13 diferencias
  // de 16 bits. El mínimo Int16 indica identidad perdida, sin interpolación.
  private(set) var bytes = Data()
  private var origin: [Double?]?
  private var last = -1
  private var previousBin = -1
  let rate: Int

  init(rate: Int = 10) throws {
    guard [5, 10, 15, 30].contains(rate) else { throw Invalid.configuration }
    self.rate = rate
    bytes.reserveCapacity(30 * 40 * rate)
  }

  private mutating func store<T: FixedWidthInteger>(_ x: T) {
    var v = x.littleEndian
    withUnsafeBytes(of: &v) { bytes.append(contentsOf: $0) }
  }

  mutating func add(seconds: Double, rg: [Double?]) throws {
    guard seconds.isFinite && seconds >= 0 && seconds < 40 else { throw Invalid.time }
    let stamp = Int((seconds * 1_000_000).rounded())
    guard stamp > last && stamp < 40_000_000 else { throw Invalid.time }
    guard
      rg.count == 13
        && rg.allSatisfy({ value in
          guard let value else { return true }
          return value.isFinite && abs(value) <= 255
        })
    else { throw Invalid.region }
    last = stamp
    if origin == nil { origin = rg }
    // Mantener el primer cuadro de cada intervalo, tolerando el redondeo del PTS.
    let bin = min((stamp * rate + rate / 2) / 1_000_000, 40 * rate - 1)
    guard bin > previousBin, let reference = origin else { return }
    previousBin = bin
    store(UInt32(stamp))
    for k in rg.indices {
      if let v = rg[k], let ref = reference[k] {
        // 1/64 de nivel cubre incluso el cambio entero entre −255 y +255.
        store(Int16(((v - ref) * 64).rounded()))
      } else {
        store(Int16.min)
      }
    }
  }
}

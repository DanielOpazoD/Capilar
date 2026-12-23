import Foundation

/// Prototipo aislado para una región ya seguida. Requiere ventanas sincronizadas
/// y una referencia de reposo. El paquete no almacena identificación ni tiempo.
struct Perfil391 {
  enum Invalid: Error { case frequency, incomplete, color, range }
  let step: Int

  init(hz: Int) throws {
    guard [1, 2, 4].contains(hz) else { throw Invalid.frequency }
    step = 4 / hz
  }

  static func contrast(mean: [Double], rest: [Double]) throws -> Double {
    guard mean.count == 3 && rest.count == 3,
          (mean + rest).allSatisfy({ $0.isFinite && (0...255).contains($0) })
    else { throw Invalid.color }
    let delta = zip(mean, rest).map { 100 * log(($0 + 0.5) / ($1 + 0.5)) }
    return 0.74 * delta[1] + 0.26 * delta[2] - delta[0]
  }

  /// Ventanas a 4 Hz empezando medio segundo tras la retirada del operador.
  /// La ausencia de una muestra impide emitir el perfil completo.
  func encode(_ samples: [Double?]) throws -> Data {
    guard samples.count == 38, samples.allSatisfy({ $0?.isFinite == true })
    else { throw Invalid.incomplete }
    var bytes = Data()
    for i in stride(from: 0, to: 38, by: step) {
      guard let value = samples[i], value.isFinite else { throw Invalid.incomplete }
      guard var quantized = Int16(exactly: (value * 64).rounded(.toNearestOrEven))?.littleEndian
      else { throw Invalid.range }
      withUnsafeBytes(of: &quantized) { bytes.append(contentsOf: $0) }
    }
    return bytes
  }

  func decode(_ bytes: Data) throws -> [Double] {
    guard bytes.count == 2 * ((38 + step - 1) / step) else { throw Invalid.incomplete }
    let packet = Array(bytes)
    return stride(from: 0, to: bytes.count, by: 2).map {
      let bits = UInt16(packet[$0]) | (UInt16(packet[$0 + 1]) << 8)
      return Double(Int16(bitPattern: bits)) / 64
    }
  }
}

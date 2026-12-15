import Foundation

// Exportador independiente para el ensayo de ajuste. Recibe solo rutas.
// Jamás crea una señal si el motor se abstuvo.
@main
struct Series {
  static func main() throws {
    let engine = try Decision.engine()
    for path in CommandLine.arguments.dropFirst() {
      try autoreleasepool {
        let url = URL(fileURLWithPath: path)
        let clip = try Reader.read(url, preparingPulp: true)
        let m = try Decision.run(clip, url: url, engine: engine, level: .pulp)
        guard let region = m.shot, let detail = m.pulp else { throw Problem("Sin serie palmar.") }
        let first = m.c.start
        let signal = (first..<region.upperBound).map { i -> [Double] in
          let rgb = m.area.rgb[i] / (detail.gains?[i-region.lowerBound] ?? 1)
          return [m.t[i] - m.clockStart, rgb.r, rgb.g, rgb.b]
        }
        let row: [String:Any] = ["id":url.deletingPathExtension().lastPathComponent,
                                "actual":m.clockDuration,"observed":signal]
        let data = try JSONSerialization.data(withJSONObject: row, options: [.sortedKeys])
        print(String(decoding: data, as: UTF8.self))
      }
    }
  }
}

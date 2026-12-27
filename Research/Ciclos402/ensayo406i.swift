import Foundation

// Usa el fantoma BGRA de 386, el codificador de Apple y el calibrador Swift del iPhone.
@main
struct Ensayo406i {
  static func main() throws {
    let out = URL(fileURLWithPath: CommandLine.arguments[1])
    for t in [7.0, 8.5, 7.9, 8.0] {
      for double in [false, true] {
        for amplitude in [6.0, 18.0] {
          for ceiling in [1.0, 0.899] {
            for rate in [12, 2] {
              try autoreleasepool {
                try Camara386.run(
                  Camara386.Scene(
                    t90: t, ceiling: ceiling, amplitude: amplitude, double: double, mbps: rate),
                  out)
              }
            }
          }
        }
      }
    }
  }
}

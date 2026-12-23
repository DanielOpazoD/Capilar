import Foundation

@main
struct Ensayo391 {
  static func main() throws {
    let one = try Perfil391(hz: 1)
    let rest = [91.0, 82.0, 74.0]
    let zero = try Perfil391.contrast(mean: rest, rest: rest)
    precondition(zero == 0)
    let g = try Perfil391.contrast(mean: [91.0, 83.0, 74.0], rest: rest)
    precondition(abs(g - 74 * log(83.5 / 82.5)) < 1e-10)
    var edge = [Double?](repeating: 0, count: 38)
    edge[0] = nil
    precondition((try? one.encode(edge)) == nil)
    edge[0] = 512
    precondition((try? one.encode(edge)) == nil)
    edge[0] = -512
    edge[4] = -0.5 / 64
    edge[8] = 1.5 / 64
    let limits = try one.decode(one.encode(edge))
    precondition(Array(limits.prefix(3)) == [-512, 0, 2.0 / 64])
    let input = FileHandle.standardInput.readDataToEndOfFile()
    let traces = try JSONDecoder().decode([[Double]].self, from: input)
    for trace in traces {
      for hz in [1, 2, 4] {
        let codec = try Perfil391(hz: hz)
        let packet = try codec.encode(trace)
        let values = try codec.decode(packet)
        for (j, v) in values.enumerated() {
          precondition(abs(trace[codec.step * j] - v) <= 1.0 / 128)
        }
        print(packet.base64EncodedString())
      }
    }
  }
}

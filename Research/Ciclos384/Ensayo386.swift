import Foundation

@main struct Ensayo386 {
  struct Fixture: Decodable {
    let pts: [Double]
    let sourceRG: [[Double]]
  }
  enum Invalid: Error { case fixture, counter }
  static func test() throws {
    let first = [Double?](repeating: -255, count: 13)
    var last = [Double?](repeating: 255, count: 13)
    last[6] = nil
    var q = try Perfil386()
    try q.add(seconds: 0, rg: first)
    try q.add(seconds: 0.03, rg: last)
    try q.add(seconds: 0.1, rg: last)
    // Δ=510 → 32640 → 0x7f80, pérdida → 0x8000.
    guard q.bytes.count == 60, q.bytes[34] == 128, q.bytes[35] == 127, q.bytes[46] == 0,
      q.bytes[47] == 128
    else { throw Invalid.counter }
    do {
      try q.add(seconds: 0.1, rg: last)
      throw Invalid.counter
    } catch Perfil386.Invalid.time {}
    do {
      try q.add(seconds: 0.2, rg: [.nan])
      throw Invalid.counter
    } catch Perfil386.Invalid.region {}
    do {
      try q.add(seconds: 40, rg: last)
      throw Invalid.counter
    } catch Perfil386.Invalid.time {}
  }
  static func main() throws {
    try test()
    let root = URL(fileURLWithPath: CommandLine.arguments[1])
    let files = try FileManager.default.contentsOfDirectory(
      at: root, includingPropertiesForKeys: nil
    ).filter {
      $0.lastPathComponent.hasSuffix("-12.json")
    }
    guard files.count == 16 else { throw Invalid.fixture }
    for file in files {
      let x = try JSONDecoder().decode(Fixture.self, from: Data(contentsOf: file))
      guard x.pts.count == 360 && x.sourceRG.count == 360 else { throw Invalid.fixture }
      for rate in [5, 10, 15, 30] {
        var profile = try Perfil386(rate: rate)
        for (pts, source) in zip(x.pts, x.sourceRG) {
          try profile.add(seconds: pts, rg: source)
        }
        guard profile.bytes.count == 30 * 12 * rate else { throw Invalid.counter }
        try profile.bytes.write(
          to: file.deletingPathExtension().appendingPathExtension("\(rate).bin"), options: .atomic)
      }
    }
    print("386 · 16 estímulos, cuatro frecuencias verificadas")
  }
}

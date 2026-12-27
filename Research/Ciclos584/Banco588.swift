import Foundation

/// Configuraciones de cámara y fuentes virtuales para una réplica independiente.
@main struct Banco588 {
  typealias Trial = Banco580.Trial

  static func duration(_ i: Int) -> Double {
    let z = Double(Banco580.permute(UInt64(58_800_000 + i)) >> 11) / 9_007_199_254_740_992
    let j = (i % 8) * 3 % 8
    let w = (Double(j) + 0.1 + 0.8 * z) / 8
    switch i / 8 {
    case 0: return 1.05 + w * 1.95
    case 1: return 3.00 + w * 3.00
    case 2: return 6.00 + w * 1.50
    default: return 7.50 + w * 0.50
    }
  }

  static func main() throws {
    let root = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
    let worker = Int(CommandLine.arguments[2])!
    var plan = [Trial]()
    for i in 0..<32 {
      let block = i / 4
      let m = (i + block) % 4
      let lag = Double((block + m) % 4) * 0.18
      var labels = [
        "llega", "neutra", "contaminada", "pendiente", "detenida", "giro", "aditiva",
        "sombraA", "sombraB", "mixta",
      ]
      if m == block % 4 { labels.append("copia") }
      for (j, label) in labels.enumerated() {
        let id = String(Banco580.permute(UInt64(588000 + 16 * i + j)), radix: 16)
        let d = label == "pendiente" ? 8.05 + Double((i * 5) % 32) * 0.053 : duration(i)
        plan.append(
          Trial(
            profile: 58800 + i, kind: label, d: d, lamp: m >= 2, rest: m % 2 == 0,
            lag: lag, file: id + ".json", releaseUS: 4_000_000))
      }
    }
    precondition(plan.count == 328)
    plan.sort { $0.file < $1.file }
    if worker == 0 {
      let encoder = JSONEncoder()
      encoder.outputFormatting = [.sortedKeys, .prettyPrinted]
      try encoder.encode(plan).write(
        to: root.appendingPathComponent("pruebas.json"), options: .withoutOverwriting)
    }
    // Las trayectorias RGB idénticas comparten el mismo archivo físico.
    let shared = ["sombraA", "sombraB", "mixta", "copia"]
    let renders = plan.filter { !shared.contains($0.kind) }
    precondition(renders.count == 224)
    for (j, trial) in renders.enumerated() where j % 4 == worker {
      try Banco580.run(trial, root)
      print(trial.file)
      fflush(stdout)
    }
  }
}

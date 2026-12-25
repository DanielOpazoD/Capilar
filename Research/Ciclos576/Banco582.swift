import Foundation

/// Plan nuevo. Solo se reutilizan el generador de cuadros de 580 y el capturador de la app.
@main struct Banco582 {
  typealias Trial = Banco580.Trial

  static func duration(_ id: Int) -> Double {
    // Recorrido estratificado con fluctuación dentro de la celda, independiente de la clase.
    let seed = Banco580.permute(UInt64(58_200_000 + id))
    let u = Double(seed >> 11) / 9_007_199_254_740_992
    let index = id / 4 * 4 + ((id * 3 + id / 4) % 4)
    let position = Double(index) + 0.1 + 0.8 * u
    switch id {
    case 0..<8: return 1.25 + position * (1.75 / 8)
    case 8..<24: return 3 + (position - 8) * (3.0 / 16)
    case 24..<36: return 6 + (position - 24) * (1.5 / 12)
    default: return 7.5 + (position - 36) * (0.5 / 12)
    }
  }

  static func main() throws {
    let root = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
    let worker = Int(CommandLine.arguments[2])!
    var plan = [Trial]()
    for i in 0..<48 {
      let block = i / 4
      let m = (i + block) % 4
      let lag = Double((m + block) % 4) * 0.17
      var labels = [
        "llega", "neutra", "contaminada", "nula", "detenida", "deriva", "sombra", "aditiva",
        "giro", "pendiente",
      ]
      if m == (block + block / 4) % 4 { labels.append("copia") }
      for (j, kind) in labels.enumerated() {
        let token = String(Banco580.permute(UInt64(582000 + i * 16 + j)), radix: 16)
        let d = kind == "pendiente" ? 8.12 + 0.031 * Double((i * 17) % 48) : duration(i)
        plan.append(
          Trial(
            profile: 58200 + i, kind: kind, d: d, lamp: m >= 2, rest: m % 2 == 0, lag: lag,
            file: token + ".json", releaseUS: 4_000_000))
      }
    }
    precondition(plan.count == 492)
    plan.sort { $0.file < $1.file }
    if worker == 0 {
      let encoder = JSONEncoder()
      encoder.outputFormatting = [.sortedKeys, .prettyPrinted]
      try encoder.encode(plan).write(
        to: root.appendingPathComponent("pruebas.json"), options: .withoutOverwriting)
    }
    for (j, trial) in plan.enumerated() where j % 4 == worker {
      try Banco580.run(trial, root)
      print(trial.file)
      fflush(stdout)
    }
  }
}

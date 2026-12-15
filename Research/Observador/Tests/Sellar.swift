import Foundation

@main struct Sellar {
    static func main() throws {
        let dir = URL(fileURLWithPath: CommandLine.arguments[1])
        let data = try Data(contentsOf: dir.appendingPathComponent("respuestas.json"))
        try Sello.sellar(data).write(to: dir.appendingPathComponent("pack/banco.bin"), options: .atomic)
    }
}

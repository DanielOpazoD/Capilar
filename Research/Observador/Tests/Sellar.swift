import Foundation
import CryptoKit

@main struct Sellar {
    static func main() throws {
        let dir = URL(fileURLWithPath: CommandLine.arguments[1])
        let data = try Data(contentsOf: dir.appendingPathComponent("respuestas.json"))
        let p = try JSONDecoder().decode(Programa.self, from: Data(contentsOf: dir.appendingPathComponent("pack/programa.json")))
        let rows = try JSONDecoder().decode([String: Clave].self, from: data)
        let orden = try p.secuencia()
        let unicas = orden.filter { !$0.visto && !$0.bloque.practica }
        guard Set(rows.keys) == Set(p.hashes.keys), huella(data) == p.answers,
              unicas.filter({ rows[$0.id]?.truth != nil }).count == 90 else { throw Problema("Claves inválidas.") }
        let file = dir.appendingPathComponent("pack/banco.bin")
        if !FileManager.default.fileExists(atPath: file.path) {
            try Sello.sellar(data).write(to: file, options: .atomic)
        }
        let packed = try Data(contentsOf: file)
        let box = try AES.GCM.SealedBox(combined: packed.dropFirst(32))
        let verified = try AES.GCM.open(box, using: SymmetricKey(data: packed.prefix(32)))
        guard verified == data else { throw Problema("Contenido del banco dañado.") }
        print("OK · integridad del paquete y esquema de las referencias")
    }
}

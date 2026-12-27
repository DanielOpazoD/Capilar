import Foundation
import CryptoKit

struct Problema: LocalizedError {
    let errorDescription: String?
    init(_ text: String) { errorDescription = text }
}

func huella(_ bytes: Data) -> String {
    SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
}

struct Bloque: Codable {
    let block: Int
    let clips: [String]
}

struct Ensayo {
    let bloque: Bloque
    let posicion: Int
    let repetido: Bool
    var id: String { bloque.clips[posicion] }
}

struct Programa: Codable {
    let version: Int
    let pilot: String
    let blocks: [Bloque]
    let hashes: [String: String]
    let commit, plan, answers: String

    func secuencia() throws -> [Ensayo] {
        var first = [String: Int]()
        var repeats = Set<String>()
        var sequence = [Ensayo]()
        let invalido = Problema("El calendario está incompleto o no corresponde a esta versión.")
        guard version == 2, blocks.count == 11, hashes.count == 100,
              pilot.count == 16, pilot.allSatisfy(\.isHexDigit),
              Set(hashes.values).count == 100,
              hashes.keys.allSatisfy({ $0.count == 24 && $0.allSatisfy(\.isHexDigit) }) else { throw invalido }
        for (i,b) in blocks.enumerated() {
            guard b.block == i+1, b.clips.count == 10 else { throw invalido }
            for (index, clip) in b.clips.enumerated() {
                let original = first[clip]
                if let original {
                    guard b.block-original >= 5, repeats.insert(clip).inserted else { throw invalido }
                } else {
                    first[clip] = b.block
                }
                sequence.append(Ensayo(bloque: b, posicion: index, repetido: original != nil))
            }
        }
        guard Set(first.keys) == Set(hashes.keys), repeats.count == 10 else { throw invalido }
        return sequence
    }
}

struct Clave: Codable {
    let truth: Double?
    let hz: Int
    let glove: Bool
    let scene: String
    let onset: Double
    let seconds: Double?
    let point: Bool?
    let lo, hi: Double?
    var puntual: Double? {
        guard point == true, let seconds else { return nil }
        return Double(String(format: "%.2f", seconds))
    }
    var cuadro: Double? { truth.map { ceil($0 * Double(hz)) / Double(hz) } }
}

// El secreto acompaña al paquete local. Evita revelar respuestas por accidente.
// No ofrece seguridad ante una persona que inspeccione el ejecutable o sus archivos.
enum Sello {
    static func sellar(_ data: Data) throws -> Data {
        let key = SymmetricKey(size: .bits256)
        let box = try AES.GCM.seal(data, using: key)
        guard let bytes = box.combined else { throw Problema("No se pudo sellar el banco.") }
        return key.withUnsafeBytes { Data($0) } + bytes
    }

    static func abrir(_ data: Data, programa: Programa, historial: Registro, ensayos: [Ensayo]) throws -> [String: Clave] {
        try historial.validar(ensayos)
        guard historial.respuestas.count == ensayos.count, !ensayos.isEmpty,
              historial.programa == programa.pilot, data.count > 32 else {
            throw Problema("Faltan observaciones para abrir los resultados.")
        }
        let box = try AES.GCM.SealedBox(combined: data.dropFirst(32))
        let raw = try AES.GCM.open(box, using: SymmetricKey(data: data.prefix(32)))
        guard huella(raw) == programa.answers else { throw Problema("Las referencias cambiaron.") }
        let claves = try JSONDecoder().decode([String: Clave].self, from: raw)
        guard Set(claves.keys) == Set(programa.hashes.keys) else { throw Problema("Faltan referencias.") }
        return claves
    }
}

struct Intento: Codable {
    var pases = 0
    var vistoCompleto = false
}

struct Respuesta: Codable {
    let id: String
    let valor: Double?
    let pases: Int
}

func leerTiempo(_ text: String) -> Double? {
    let s = text.trimmingCharacters(in: .whitespacesAndNewlines).replacingOccurrences(of: ",", with: ".")
    guard s.allSatisfy({ "0123456789.".contains($0) }), let n = Double(s),
          n.isFinite, n > 0, n <= 40 else { return nil }
    return n
}

struct Registro: Codable {
    let programa: String
    let huellaPrograma: String
    var respuestas = [Respuesta]()
    var actual = Intento()

    func validar(_ calendario: [Ensayo]) throws {
        guard respuestas.count <= calendario.count, actual.pases >= 0,
              !actual.vistoCompleto || actual.pases > 0 else {
            throw Problema("El registro local está incompleto.")
        }
        for (a, e) in zip(respuestas, calendario) {
            guard a.id == e.id, a.pases > 0,
                  a.valor.map({ $0.isFinite && $0 > 0 && $0 <= 40 }) ?? true else {
                throw Problema("El registro no coincide con este calendario. Se conserva sin cambios.")
            }
        }
    }
}

struct Almacen {
    let carpeta: URL
    var ruta: URL { carpeta.appendingPathComponent("registro.json") }

    init(base: URL, id: String) throws {
        carpeta = base.appendingPathComponent(id, isDirectory: true)
        try FileManager.default.createDirectory(at: carpeta, withIntermediateDirectories: true,
                                               attributes: [.posixPermissions: 0o700])
    }

    func leer(_ hash: String, _ calendario: [Ensayo]) throws -> Registro {
        let id = carpeta.lastPathComponent
        guard FileManager.default.fileExists(atPath: ruta.path) else {
            return Registro(programa: id, huellaPrograma: hash)
        }
        let r = try JSONDecoder().decode(Registro.self, from: Data(contentsOf: ruta))
        guard r.programa == id, r.huellaPrograma == hash else { throw Problema("Cambió el banco local.") }
        try r.validar(calendario)
        return r
    }

    func escribir(_ data: Data, en url: URL) throws {
        try data.write(to: url, options: .atomic)
        try FileManager.default.setAttributes([.posixPermissions: 0o600], ofItemAtPath: url.path)
    }

    func guardar(_ r: Registro) throws {
        try escribir(JSONEncoder().encode(r), en: ruta)
    }
}

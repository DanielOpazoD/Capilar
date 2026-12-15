import Foundation
import CryptoKit

struct Problema: LocalizedError {
    let errorDescription: String?
    init(_ text: String) { errorDescription = text }
}

func huella(_ bytes: Data) -> String {
    SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
}

enum Metodo: String, Codable, CaseIterable {
    case mental, reloj
    var nombre: String { self == .mental ? "Conteo mental" : "Cronómetro visible" }
}

struct Bloque: Codable {
    let method: Metodo
    let session, block: Int
    let clips: [String]
    var practica: Bool { block == 0 }
}

struct Ensayo {
    let bloque: Bloque
    let posicion: Int
    let repetido: Bool
    let visto: Bool
    var id: String { bloque.clips[posicion] }
    var metodo: Metodo { bloque.method }
}

struct Programa: Codable {
    let pilot: String
    let blocks: [Bloque]
    let hashes: [String: String]
    let commit, plan, answers: String

    func secuencia() throws -> [Ensayo] {
        var seen = Set<String>(), counted = Set<String>(), exercises = Set<String>()
        var sequence = [Ensayo]()
        for b in blocks {
            for (index, clip) in b.clips.enumerated() {
                let repeated = !counted.insert(b.method.rawValue + clip).inserted
                let previous = !seen.insert(clip).inserted
                if b.practica { exercises.insert(clip) }
                sequence.append(Ensayo(bloque: b, posicion: index, repetido: repeated, visto: previous))
            }
        }
        let valid = sequence.filter { !$0.bloque.practica }
        guard seen == Set(hashes.keys), seen.count == 104, sequence.count == 224,
              pilot.count == 16, pilot.allSatisfy(\.isHexDigit),
              Set(hashes.values).count == 104, exercises.count == 4,
              exercises.isDisjoint(with: valid.map(\.id)), valid.count == 220,
              hashes.keys.allSatisfy({ $0.count == 24 && $0.allSatisfy(\.isHexDigit) }),
              Metodo.allCases.allSatisfy({ m in
                  let rows = valid.filter { $0.metodo == m }
                  return Set(rows.map(\.id)).count == 100 && rows.filter(\.repetido).count == 10 &&
                      rows.filter { !$0.visto }.count == 50
              }) else { throw Problema("El calendario está incompleto o alterado.") }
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

enum DecisionHumana: String, Codable {
    case tiempo, sinCambio, noEvaluable, errorDePulsacion
}

struct Marca: Codable {
    let reloj: Double
    let video: Double
}

struct Intento: Codable {
    var pases = 0
    var inicio: Marca?
    var fin: Marca?
    var detenido = false
    var segundos: Double? {
        guard let inicio, let fin, fin.reloj > inicio.reloj else { return nil }
        return fin.reloj - inicio.reloj
    }
}

struct Respuesta: Codable {
    let id: String
    let metodo: Metodo
    let decision: DecisionHumana
    let valor: Double?
    let toma: Intento
    let fecha: Date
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
        guard respuestas.count <= calendario.count, actual.pases >= 0 else {
            throw Problema("El registro local está incompleto.")
        }
        for (a, e) in zip(respuestas, calendario) {
            guard a.id == e.id, a.metodo == e.metodo, a.toma.detenido, a.toma.pases > 0,
                  (a.decision == .tiempo) == (a.valor != nil),
                  a.valor.map({ $0 > 0 && $0 <= 40 }) ?? true,
                  e.metodo != .reloj || a.valor == nil || a.valor == a.toma.segundos else {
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

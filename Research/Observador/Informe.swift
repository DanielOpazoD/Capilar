import Foundation

private func media(_ x: [Double]) -> Double? {
    x.isEmpty ? nil : x.reduce(0, +) / Double(x.count)
}

func segundos(_ x: Double?, precision: Int = 2) -> String {
    guard let x else { return "—" }
    return String(format: "%.*f", precision, x).replacingOccurrences(of: ".", with: ",") + " s"
}

private func proporcion(_ a: Int, _ b: Int) -> String {
    guard b > 0 else { return "sin casos" }
    return "\(a)/\(b) (" + String(format: "%.1f", 100*Double(a)/Double(b)).replacingOccurrences(of: ".", with: ",") + " %)"
}

private struct Sorteo: RandomNumberGenerator {
    var state: UInt64 = 0x43a991d72
    mutating func next() -> UInt64 {
        state &+= 0x9e3779b97f4a7c15
        var z = state
        z = (z ^ (z >> 30)) &* 0xbf58476d1ce4e5b9
        z = (z ^ (z >> 27)) &* 0x94d049bb133111eb
        return z ^ (z >> 31)
    }
}

struct Par {
    let a, b, referencia: Double
    let guante: Bool
    var diferencia: Double { abs(a - referencia) - abs(b - referencia) }
}

func remuestreo(_ pares: [Par]) -> ClosedRange<Double>? {
    guard pares.count >= 20 else { return nil }
    let estratos = [false, true].map { g in pares.filter { $0.guante == g }.map(\.diferencia) }
    var rng = Sorteo()
    var deltas = [Double]()
    for _ in 0..<5000 {
        var suma = 0.0
        for grupo in estratos {
            for _ in grupo.indices { suma += grupo[Int.random(in: grupo.indices, using: &rng)] }
        }
        deltas.append(suma/Double(pares.count))
    }
    deltas.sort()
    return deltas[124]...deltas[4874]
}

struct Lectura {
    let ensayo: Ensayo
    let respuesta: Respuesta
    let clave: Clave
    var valor: Double? { respuesta.valor }
}

private func pareo(_ title: String, _ pairs: [Par], ic: Bool = false) -> [String] {
    guard !pairs.isEmpty else { return [title + " · sin pares con cifra"] }
    let a = media(pairs.map { abs($0.a - $0.referencia) })
    let b = media(pairs.map { abs($0.b - $0.referencia) })
    let dif = segundos(media(pairs.map(\.diferencia)), precision: 3)
    var lines = ["\(title) · \(pairs.count) pares",
                 "Error absoluto medio en el mismo orden   \(segundos(a))  /  \(segundos(b))   ·   Diferencia   \(dif)"]
    if ic {
        if let range = remuestreo(pairs) {
            lines.append("Intervalo del 95 % por remuestreo de escenas   \(segundos(range.lowerBound, precision: 3)) a \(segundos(range.upperBound, precision: 3))")
            lines.append(range.lowerBound > 0.05 ? "Señal a favor de Capilar en estos pares." :
                         range.upperBound < -0.05 ? "Señal a favor del observador en estos pares." :
                         "Sin ventaja clara dentro del margen prefijado.")
        } else {
            lines.append("Menos de 20 pares. Datos insuficientes para asignar ventaja.")
        }
    }
    return lines
}

private func rendimiento(_ title: String, _ rows: [Lectura], _ valor: (Lectura) -> Double?) -> [String] {
    let positivas = rows.filter { $0.clave.truth != nil }
    let controles = rows.filter { $0.clave.truth == nil }
    var errores = [Double]()
    var aciertos = 0
    for r in positivas {
        guard let x = valor(r), let t = r.clave.truth else { continue }
        errores.append(x-t)
        if abs(x-t) <= max(0.15, 0.05*t) { aciertos += 1 }
    }
    var lineas = [title,
        "Con cifra   " + proporcion(errores.count, positivas.count) + "    ·    Dentro del margen sobre el total   " + proporcion(aciertos, positivas.count),
        "Error absoluto medio   " + segundos(media(errores.map(abs))) + "    ·    Sesgo   " + segundos(media(errores)),
        "Controles con cifra   " + proporcion(controles.filter { valor($0) != nil }.count, controles.count)]
    for cerca in [false, true] {
        let lista = positivas.filter { !cerca || abs($0.clave.truth! - 3) <= 0.5 }
        let pares = lista.compactMap { r in valor(r).map { ($0, r.clave.truth!) } }
        let lado = pares.filter { ($0.0 >= 3) == ($0.1 >= 3) }.count
        lineas.append((cerca ? "Entre 2,5 y 3,5 s" : "Corte de 3 s") +
            "    ·    Mismo lado \(lado)    ·    Otro lado \(pares.count-lado)    ·    Sin cifra \(lista.count-pares.count)")
    }
    return lineas
}

struct Informe {
    let texto: String
    let csv: String

    init(ensayos: [Ensayo], registro: Registro, claves: [String: Clave]) throws {
        try registro.validar(ensayos)
        guard registro.respuestas.count == ensayos.count, !ensayos.isEmpty else {
            throw Problema("El piloto todavía no ha terminado.")
        }
        var datos = [Lectura]()
        for (e, a) in zip(ensayos, registro.respuestas) where !e.bloque.practica {
            guard let clave = claves[e.id] else { throw Problema("Falta la referencia de una escena.") }
            datos.append(Lectura(ensayo: e, respuesta: a, clave: clave))
        }
        let originales = datos.filter { !$0.ensayo.repetido }
        let unicas = originales.filter { !$0.ensayo.visto }
        let reloj = Dictionary(uniqueKeysWithValues: originales.filter { $0.ensayo.metodo == .reloj }.map { ($0.ensayo.id, $0) })
        var resumen = ["Capilar   /   Piloto individual", "",
            "Un observador · \(unicas.count) vídeos sintéticos únicos · Capilar 2.1.8",
            "La referencia es el T90 programado desde el primer cuadro de retirada. No es una validación clínica ni una estimación de la media humana.",
            "", "01     Comparación principal",
            "Solo se comparan las escenas con cifra en ambos métodos. Una diferencia positiva indica menor error de Capilar. Los resultados pueden cambiar al considerar cuántas veces respondió cada método.", ""]
        var secundarios = [String]()
        var cobertura = [String]()
        for m in Metodo.allCases {
            let grupo = originales.filter { $0.ensayo.metodo == m }
            func pares(_ seleccion: [Lectura], cuadro: Bool = false, otro: (Lectura) -> Double?) -> [Par] {
                seleccion.compactMap { r in
                    guard let a = r.valor, let b = otro(r), let t = cuadro ? r.clave.cuadro : r.clave.truth else { return nil }
                    return Par(a: a, b: b, referencia: t, guante: r.clave.glove)
                }
            }
            let titulo = m.nombre + "  /  Capilar"
            resumen += pareo(titulo, pares(grupo) { $0.clave.puntual }, ic: true) + [""]
            cobertura += rendimiento(m.nombre, grupo, { $0.valor })
            for controles in [false, true] {
                let g = grupo.filter { ($0.clave.truth == nil) == controles }
                let counts = Dictionary(grouping: g, by: { $0.respuesta.decision }).mapValues(\.count)
                cobertura.append((controles ? "Controles" : "Recuperaciones") +
                    "    ·    Sin cambio \(counts[.sinCambio] ?? 0)    ·    No evaluables \(counts[.noEvaluable] ?? 0)    ·    Fallos de pulsación \(counts[.errorDePulsacion] ?? 0)")
            }
            cobertura.append("")
            let base = Dictionary(uniqueKeysWithValues: grupo.map { ($0.ensayo.id, $0) })
            let repetidas = datos.filter { $0.ensayo.metodo == m && $0.ensayo.repetido }
            let cambios = repetidas.compactMap { r -> Double? in
                guard let x = r.valor, let z = base[r.ensayo.id]?.valor else { return nil }
                return abs(x-z)
            }
            secundarios += [m.nombre + "   ·   Diferencia absoluta media al repetir   " + segundos(media(cambios)) + "   ·   \(cambios.count)/\(repetidas.count) pares"]
            secundarios += pareo(titulo + "   ·   Primera exposición", pares(grupo.filter { !$0.ensayo.visto }) { $0.clave.puntual })
            let limpias = grupo.filter { $0.respuesta.toma.pases == 1 }
            secundarios += pareo(titulo + "   ·   Sin reintentos (\(grupo.count-limpias.count) excluidos)", pares(limpias) { $0.clave.puntual })
            secundarios += pareo(titulo + "   ·   Fin en el primer cuadro ≥ 90 %", pares(grupo, cuadro: true) { $0.clave.puntual })
            secundarios += pareo(m.nombre + "  /  Cruce interno cuando solo se permite intervalo",
                                pares(grupo.filter { $0.clave.point == false }) { $0.clave.seconds })
            if m == .mental {
                secundarios += pareo("Conteo mental  /  Cronómetro visible", pares(grupo) { reloj[$0.ensayo.id]?.valor })
            }
            secundarios.append("")
        }
        cobertura += rendimiento("Capilar 2.1.8 · Cifra consultable redondeada a centésimas", unicas, { $0.clave.puntual })
        let buenos = unicas.filter { $0.clave.truth != nil }
        let controles = unicas.filter { $0.clave.truth == nil }
        let intervalos = buenos.filter { $0.clave.lo != nil && $0.clave.hi != nil }
        let incluyen = intervalos.filter { $0.clave.lo! <= $0.clave.truth! && $0.clave.hi! >= $0.clave.truth! }
        cobertura += ["Solo intervalo   \(buenos.filter { $0.clave.point == false }.count)    ·    Rechazos   \(buenos.filter { $0.clave.seconds == nil }.count)",
                      "Intervalos que incluyen la referencia (también los que acompañan una cifra)   " + proporcion(incluyen.count, intervalos.count),
                      "Controles con cualquier salida, incluido solo intervalo   " + proporcion(controles.filter { $0.clave.seconds != nil }.count, controles.count)]
        resumen += ["02     Cobertura y errores", "El margen es el mayor entre 0,15 s y el 5 % del T90. El sesgo es lectura menos referencia. El corte de 3 s es exploratorio.", ""]
        resumen += cobertura + ["", "03     Análisis secundarios", "Los cruces internos carecen de autorización para presentarse como un tiempo puntual. Se evalúan aquí solo como diagnóstico del algoritmo.", ""]
        resumen += secundarios + ["El cronómetro incluye la reacción en ambas pulsaciones y el efecto de ver los dígitos. No se corrigen estas latencias.",
            "El intervalo por remuestreo solo refleja variación entre vídeos de este banco. La simulación, la compresión y la visibilidad del pulpejo limitan la comparación.",
            "Banco   " + registro.huellaPrograma]
        texto = resumen.joined(separator: "\n")
        var filas = ["id,sesion,bloque,posicion,metodo,repeticion,ya_visto,pases,decision,humano_s,inicio_video_s,fin_video_s,referencia_s,primer_cuadro_s,inicio_referencia_s,fps,guante,escena,capilar_punto_s,limite_inf_s,limite_sup_s,cruce_interno_s"]
        for r in datos {
            let e = r.ensayo, a = r.respuesta, c = r.clave
            func n(_ x: Double?) -> String { x.map { String(format: "%.6f", $0) } ?? "" }
            let fila: [String] = [e.id, String(e.bloque.session), String(e.bloque.block), String(e.posicion+1),
                e.metodo.rawValue, e.repetido ? "1" : "0", e.visto ? "1" : "0", String(a.toma.pases),
                a.decision.rawValue, n(a.valor), n(a.toma.inicio?.video), n(a.toma.fin?.video), n(c.truth),
                n(c.cuadro), n(c.onset), String(c.hz), c.glove ? "1" : "0", c.scene,
                n(c.puntual), n(c.lo), n(c.hi), n(c.seconds)]
            filas.append(fila.joined(separator: ","))
        }
        csv = filas.joined(separator: "\n") + "\n"
    }
}

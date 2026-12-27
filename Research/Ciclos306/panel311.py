"""Panel local de auditoría. Se genera sin enviar datos y funciona sin red."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / (name + "311.json")).read_text())


def number(v, n=1):
    return f"{v:.{n}f}".replace(".", ",")


def pc(v):
    return number(100 * v) + " %"


CSS = """
*{box-sizing:border-box}
body{margin:0;background:#f3f5f2;color:#192f36;font:16px/1.48 -apple-system,BlinkMacSystemFont,Arial,sans-serif;font-variant-numeric:tabular-nums}
main{margin:0 auto;width:min(100% - 32px,960px);padding:30px 0 42px}
header,footer,.flex,.legend{display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px 14px;align-items:center}
header,footer{color:#4b6268;padding:0 0 14px;border-bottom:1px solid #cfd9d6;font-size:14px}
header strong{color:#096358;letter-spacing:.05em}
h1{font-size:clamp(26px,4.6vw,42px);line-height:1.12;letter-spacing:-.035em;max-width:740px;margin:32px 0 12px}
p{max-width:78ch;margin:10px 0 18px}
h2{font-size:21px;line-height:1.25;letter-spacing:-.02em;margin:0 0 12px}
section{background:white;border:1px solid #d6dfdc;border-radius:15px;padding:clamp(15px,3vw,26px);margin:18px 0}
section p:last-child{margin-bottom:0}
.note{color:#814317;padding:12px 14px;border-left:4px solid #c77833;background:#fff5e8}
small,.sub,.legend{color:#486069;font-size:14px}
input{clip-path:inset(50%);width:1px;height:1px;position:absolute}
label{cursor:pointer;display:inline-block;border:1px solid #bacdc9;border-radius:7px;padding:7px 11px;margin:0 5px 6px 0;font-weight:600;font-size:14px}
input:focus-visible+label{outline:3px solid #e29a54}
input:checked+label{background:#075f56;color:white;border-color:#075f56}
.plots{display:none}
.legend{justify-content:flex-start;margin:10px 0 18px}
i{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:5px}
.ok{background:#087568}.miss{background:#dc9046}.empty{background:#e5eeeb}
.track{height:18px;display:flex;overflow:hidden;border-radius:4px;background:#e5eeeb;margin:6px 0 5px}
.row{padding:10px 0;border-top:1px solid #e5eeeb}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.grid section{margin:0}
table{font-size:15px;border-collapse:collapse;width:100%;text-align:right}
th,td{padding:10px 0 9px 5px;border-bottom:1px solid #e1eae9}
th{font-size:13px;color:#435962}
th:first-child,td:first-child{text-align:left;padding-left:0}
footer{padding-top:10px;border:0}
@media(max-width:750px){.grid{grid-template-columns:1fr}main{width:calc(100% - 22px);padding-top:20px}label{padding:7px}.flex .sub{width:100%}td,th{font-size:13px}.legend{gap:6px 9px}.legend,.sub{font-size:13px}}
"""


def plot(z):
    a = z["310"]
    head = f'<p class="sub">{a["positive"]:,} recuperaciones · {a["controls"]:,} controles · {a["hands"]:,} manos simuladas</p>'.replace(
        ",", "."
    )
    body = []
    for k in ("244", "304", "310"):
        r = z[k]
        hits = r["hit"]
        pct = 100 / r["positive"]
        bad = r["valid"] - hits
        body.append(f"""<div class="row"><div class="flex"><strong>Capilar {k}</strong><span>{hits} aciertos de {r["valid"]} cifras · {pc(r["coverage"])} de cobertura</span></div>
        <div class="track"><span class="ok" style="width:{hits * pct:.4f}%"></span><span class="miss" style="width:{bad * pct:.4f}%"></span></div>
        <div class="flex sub"><span>{pc(r["precision"])} de acierto entre cifras · Error medio {number(r["mae"], 3)} s</span>
        <span>{r["fp"]} {"falsa alarma" if r["fp"] == 1 else "falsas alarmas"} · {r["large"]} errores ≥1 s</span></div></div>""")
    return '<div class="plots">' + head + "".join(body) + "</div>"


def generate():
    r = load("Resultado")
    a = load("Auditoria")
    x = load("Rastreo")
    s = load("Intercambio")
    assert not r["advance"]
    options = [
        ("6 a 8 s", "ambos"),
        ("Con movimiento", "enMovimiento"),
        ("Contraste base", "base"),
        ("Examen", "examen"),
        ("Confirmación", "confirmacion"),
        ("Frontera de 8 s", "frontera"),
        ("Archivo", "archive"),
    ]
    css = CSS + "".join(
        f"#view{i}:checked~.chart{i}{{display:block}}" for i in range(len(options))
    )
    tabs = "".join(
        f'<input type="radio" name="serie" id="view{i}" {"checked" if i == 0 else ""}><label for="view{i}">{label}</label>'
        for i, (label, k) in enumerate(options)
    )
    graphs = "".join(
        plot(r["archive"] if k == "archive" else r["new"][k]).replace(
            'class="plots"', f'class="plots chart{i}"'
        )
        for i, (_, k) in enumerate(options)
    )
    rows = ""
    for k, name in zip(
        x,
        ["Recodificación", "Píxel entero", "Subpíxel", "Deformación", "Cámara nativa"],
    ):
        e = x[k]
        rows += f"<tr><td>{name}</td><td>{e['n']}/48</td><td>{number(e['offset'], 2)}</td><td>{number(e['p50'], 2)}</td></tr>"
    nets = ""
    for k, l in zip(
        a["families"], ["Individual", "Pares", "+ Color", "+ Mezcla local", "Conjunto"]
    ):
        z = a["families"][k]
        nets += f"<tr><td>{l}</td><td>{z['hits']}</td><td>{number(z['mae'], 3)} s</td><td>{z['highControl']}</td></tr>"
    end = a["families"]["prob"]
    low = load("Detenciones")
    wrong = [next(f for f in a["failures"] if f["key"] == d["key"]) for d in low]
    assert all(f["T"] is None for f in wrong)
    html = f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Capilar 310 · Movimiento y recuperación</title><style>{css}</style>
    <main><header><strong>CAPILAR / 306–310</strong><span>Evaluación 311 · Simulación</span></header>
    <h1>Más aciertos en rellenos lentos, pero tres falsas alarmas nuevas</h1>
    <p>Capilar 310 acertó en 170 de 768 recuperaciones de 6 a menos de 8 segundos. Son 12 más que la referencia. La precisión entre las cifras emitidas bajó del 87,8 % al 86,3 %.</p>
    <p class="note"><b>Se conserva Capilar 244.</b> Frente a esa referencia, 310 añadió una falsa alarma alrededor de los 8 segundos y dos en el archivo histórico. El error medio subió en ambos exámenes principales.</p>
    <section><h2>¿En qué escenarios cambia el resultado?</h2>{tabs}
    <div class="legend"><span><i class="ok"></i>Error &lt;0,5 s</span><span><i class="miss"></i>Error ≥0,5 s</span><span><i class="empty"></i>Sin cifra válida</span></div>
    {graphs}<p class="sub">Cada barra representa el total de recuperaciones del grupo. Los controles se cuentan aparte. Los grupos se superponen y cada mano aporta varias tomas.</p></section>
    <div class="grid"><section><h2>¿Seguimos el mismo lugar?</h2>
    <p>Desacuerdo entre zonas en píxeles sobre una imagen de 144 × 256. El origen es la zona que el lector asigna al reposo previo a la compresión.</p>
    <table><tr><th>Cambio</th><th>Pares</th><th>Origen</th><th>Trayecto</th></tr>{rows}</table>
    <p class="sub">Mediana por toma y luego entre tomas. El trayecto descuenta la transformación programada. Las parejas sin registro comparable quedan fuera.</p></section>
    <section><h2>¿Qué aprendieron las redes?</h2>
    <p>Relojes internos en {end["positives"]} recuperaciones. La última columna cuenta controles con puntuación superior a 0,95 entre {end["controls"]}.</p>
    <table><tr><th>Familia</th><th>Aciertos</th><th>Error</th><th>Controles</th></tr>{nets}</table>
    <p class="sub">Son señales internas antes de decidir si se entrega una cifra. Una puntuación alta por sí sola puede llevar a errores.</p></section></div>
    <section><h2>¿Qué pasa cuando el dedo se mueve?</h2>
    <p>En la mano 26306031, el movimiento hizo que el modelo diese casi el mismo tiempo a dos desenlaces distintos. El primero sí alcanzó el 90 %. El otro se detuvo como máximo en el 89,16 %.</p>
    <table><tr><th>Referencia</th><th>310 en reposo</th><th>310 con movimiento</th></tr>
    <tr><td>8,17 s</td><td>Sin cifra</td><td>6,60 s</td></tr>
    <tr><td>Sin cruce</td><td>Sin cifra</td><td>6,62 s</td></tr></table>
    <p>Al intercambiar solo el registro de reposo, la puntuación de cruce del control bajó de 0,971 a 0,869. La toma quieta daba 0,280. Parte del efecto se mantiene en las imágenes posteriores.</p></section>
    <section><h2>La misma detención engañó al lector dos veces</h2>
    <p>La mano simulada {low[0]["seed"]} llegó como máximo al {number((1 - low[0]["ceiling"]) * 100, 2)} %. El cruce del 90 % nunca ocurrió. Cambiar el brillo apenas alteró el resultado.</p>
    <table><tr><th>Toma</th><th>244</th><th>304</th><th>310</th><th>Puntuación</th></tr>
    {"".join(f"<tr><td>{l}</td><td>Sin cifra</td><td>Sin cifra</td><td>{number(f["times"]["310"], 2)} s</td><td>{number(f["risk"], 3)}</td></tr>" for l, f in zip(["Suave", "Con brillo"], wrong))}</table>
    <p>En {s["pairs"]} pares se intercambió solo el registro de reposo. Con el reposo de la toma quieta, la puntuación del video en movimiento se acercó a la de la toma quieta en {s["reposoFijo"]["closer"]} pares y se alejó en {s["reposoFijo"]["farther"]}. Esta prueba requiere dos videos y se usa solo para investigar.</p></section>
    <footer><span>Uso de investigación · Sin validación clínica</span><span>T90 desde el inicio estimado de la retirada</span></footer></main></html>"""
    (HERE / "Capilar310.html").write_text(html + "\n")


if __name__ == "__main__":
    generate()

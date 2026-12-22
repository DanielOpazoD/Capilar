"""Construye un informe local sin dependencias externas ni acceso a los MP4."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def num(v, digits=2):
    return f"{v:.{digits}f}".replace(".", ",")


def percentage(x):
    return num(100 * x, 1) + " %"


def render():
    result = json.loads((ROOT / "Resultado305.json").read_text())
    assert not result["advance"]
    stats = result["new"]["ambos"]
    motion = json.loads((ROOT / "Movimiento305.json").read_text())
    blind = json.loads((ROOT / "Estabilizacion305.json").read_text())
    baseline, now = stats["244"], stats["304"]
    with (ROOT / "Tomas305.csv").open() as f:
        example = [
            r
            for r in csv.DictReader(f)
            if r["serie"] == "examen" and r["seed"] == "25100005"
        ]
    assert len(example) == 8
    table = ""
    for version in ("244", "298", "304"):
        s = stats[version]
        table += f"""<tr><th scope="row">{version}</th>
        <td>{s["valid"]} <small>{percentage(s["coverage"])}</small></td>
        <td>{s["hit"]} <small>{percentage(s["precision"])}</small></td>
        <td>{num(s["mae"], 3)} s</td><td>{s["fp"]}</td></tr>"""
    states = ""
    for i, label in enumerate(
        ["Sin cambio", "Solo luz", "Solo movimiento", "Luz y movimiento"]
    ):
        pair = example[2 * i : 2 * i + 2]
        assert pair[0]["T"] and not pair[1]["T"]
        trials = ""
        for r, subject in zip(pair, ("Recuperación", "Control")):
            p = float(r["prob"])
            tick = num(float(r["304_t90"])) + " s" if r["304_t90"] else "Sin cifra"
            hue = "danger" if not r["T"] and r["304_t90"] else ""
            mark = " · falsa alarma" if hue else ""
            trials += f"""<div class="trial {hue}"><div>{subject}<b>{tick}{mark}</b></div>
            <div class="score"><div class="rail"><span style="width:{100 * p:.2f}%"></span></div>{num(p, 3)}</div></div>"""
        states += f"""<input id="view{i}" type="radio" name="escena" {"checked" if i == 2 else ""}><label for="view{i}">{label}</label>
        <div class="plots">{trials}</div>"""
    pilots = ""
    for group, label in (("examen", "Examen"), ("confirmacion", "Confirmación")):
        z = blind[group]
        pilots += f"""<tr><th scope="row">{label}</th><td>{z["positive"]}</td><td>{num(z["mae"][0], 3)} s</td><td>{num(z["mae"][1], 3)} s</td><td>{z["hit"][0]} → {z["hit"][1]}</td></tr>"""
    html = f"""<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Capilar 304 · Cuándo engaña el movimiento</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#f1f5f6;color:#123145;font:16px/1.53 system-ui,sans-serif;font-variant-numeric:tabular-nums}}
main{{max-width:930px;padding:0 24px;margin:30px auto}} header,.trial>div,.score{{display:flex;align-items:center;justify-content:space-between;gap:16px}}
header{{font-weight:750;color:#00695d;border-bottom:1px solid #bed0d3;padding-bottom:14px}}
header span{{font-weight:500;color:#425e71;font-size:.88rem;text-align:right}}
h1,h2{{line-height:1.17;letter-spacing:-.032em;text-wrap:balance}}h1{{font-size:clamp(1.9rem,4vw,3rem);margin:32px 0 14px}} h2{{font-size:1.42rem;margin:0 0 14px}} p{{margin:12px 0}}section{{background:white;border:1px solid #d9e3e6;padding:24px;border-radius:16px;margin:22px 0}}
.alert{{border-left:4px solid #b03a24;background:#ffede5;color:#812b17;padding:13px 16px;border-radius:5px}}
table{{width:100%;border-collapse:collapse;text-align:right}}th,td{{padding:10px 7px;border-bottom:1px solid #dbe3e6}}th:first-child{{text-align:left}}
thead th{{font-size:.87em;color:#4c6778;vertical-align:bottom}}small,footer,.note{{color:#486273;font-size:.88em}}small{{display:block}}
#models tbody tr:last-child{{color:#006558;background:#ecf8f4;font-weight:680}}
.options{{display:flex;gap:8px;flex-wrap:wrap;position:relative;margin-top:18px}}
input{{position:absolute;opacity:0}}label{{cursor:pointer;border:1px solid #cbdadb;font-size:.91rem;border-radius:9px;padding:9px 14px}}
input:focus-visible+label{{outline:3px solid #4098dd}}input:checked+label{{background:#00685c;color:white;border-color:#00685c}}
.plots{{order:1;width:100%;display:none}}input:checked+label+.plots{{display:block}}
.trial{{padding-top:12px}}.rail{{height:12px;background:#e6edf0;flex:1;border-radius:10px;overflow:hidden}}
.rail span{{display:block;background:#087d70;height:100%}}.danger span{{background:#b03a24}}.danger b{{color:#9b2a1c}}
.score{{font-size:.92rem;color:#485e6e}}.trial b{{text-align:right}}footer{{margin-bottom:40px}}
@media(max-width:560px){{main{{padding:0 12px}}section{{padding:16px 12px}}th,td{{padding:9px 3px;font-size:.78rem}}label{{padding:8px;font-size:.83rem;flex:1 1 42%;text-align:center}}.trial{{font-size:.9em}}}}
</style><main>
<header>Capilar 300–304 <span>Examen 305 · Solo simulación</span></header>
<h1>El movimiento puede parecer recuperación</h1>
<p>En 192 manos simuladas se compararon {now["positive"]} recuperaciones de 6 a menos de 8 s y {now["controls"]} controles detenidos. Cada mano aporta varias tomas.</p>
<div class="alert"><b>Se conserva el lector 244.</b> El candidato obtuvo {now["hit"] - baseline["hit"]} aciertos más, pero introdujo una falsa alarma y aumentó el error medio.</div>
<section><h2>¿Cuántas tomas se pudieron medir?</h2>
<table id="models"><thead><tr><th>Lector</th><th>Cifras<br>válidas</th><th>Aciertos<br>&lt;0,5 s</th><th>Error<br>medio</th><th>Falsas<br>alarmas</th></tr></thead><tbody>{table}</tbody></table>
<p class="note">La cobertura usa todas las recuperaciones. El porcentaje de aciertos y el error absoluto medio usan las cifras válidas. Se mantuvieron {now["positive"] - now["valid"]} recuperaciones sin cifra. Los intervalos incluyeron {stats["interval"]["covered"]} de {stats["interval"]["n"]} referencias.</p></section>
<section><h2>La misma mano, dos desenlaces</h2>
<p>En una toma el color alcanza el 90 % a los <b>{num(float(example[0]["T"]))} s</b>. En la otra se detiene antes del 90 %. Cambia la escena para ver qué informa 304.</p>
<div class="options" role="group" aria-label="Condición de la escena">{states}</div>
<p class="note">Cada barra indica cuánto favorecen las redes la hipótesis de cruce, en una escala de 0 a 1. El tiempo de la derecha corresponde a la decisión completa. La puntuación no representa el porcentaje de color recuperado. Caso seleccionado por su fallo.</p></section>
<section><h2>¿Ayuda estabilizar la grabación?</h2>
<p>Con el movimiento conocido del simulador y la geometría de la toma quieta, el error del reloj pasó de {num(motion["positive"]["mae"]["movimiento"], 3)} a {num(motion["positive"]["mae"]["inverso"], 3)} s en 24 recuperaciones. Después se intentó estimar el movimiento desde el propio MP4.</p>
<table><thead><tr><th>Prueba</th><th>Pares</th><th>Antes</th><th>Estabilizado</th><th>Aciertos</th></tr></thead><tbody>{pilots}</tbody></table>
<p>En confirmación, {blind["confirmacion"]["newAbove95"]} de {blind["confirmacion"]["controls"]} controles pasaron a superar 0,95 en el detector tras estabilizar. Se trata de puntuaciones internas. La regla de publicación no se volvió a ajustar.</p>
<p class="note">Experimento posterior con el reloj neuronal aislado. Sus valores incluyen propuestas que el lector completo podría rechazar. Se compararon solo casos con ambas lecturas. Faltaron {blind["examen"]["missing"] + blind["confirmacion"]["missing"]} de las 96 comparaciones.</p></section>
<section><h2>Una prueba difícil de iluminación</h2>
<p>En copias de doce manos con una mancha de luz móvil, las falsas alarmas bajaron de {result["copies"]["spot"]["244"]["fp"]} a {result["copies"]["spot"]["304"]["fp"]} entre 48 controles. El candidato entregó {result["copies"]["spot"]["304"]["valid"]} cifras en 48 recuperaciones y ninguna acertó con menos de medio segundo de error.</p>
<p class="note">Las copias reutilizan las manos del examen. Los datos no permiten trasladar este rendimiento a grabaciones clínicas.</p></section>
<footer>Uso exclusivo de investigación · Banco simulado · Sin validación clínica · Sin cambios en la app del iPhone.</footer>
</main></html>"""
    (ROOT / "Capilar304.html").write_text(html + "\n")


if __name__ == "__main__":
    render()

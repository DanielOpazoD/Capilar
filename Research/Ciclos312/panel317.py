"""Panel local de auditoría. Se genera sin enviar datos y funciona sin red."""

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / (name + "317.json")).read_text())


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
    a = z["316"]
    head = f'<p class="sub">{a["positive"]:,} recuperaciones · {a["controls"]:,} controles · {a["hands"]:,} manos simuladas</p>'.replace(
        ",", "."
    )
    body = []
    for k in ("244", "310", "316"):
        r = z[k]
        hits = r["hit"]
        pct = 100 / r["positive"]
        bad = r["valid"] - hits
        body.append(f"""<div class="row"><div class="flex"><strong>Capilar {k}</strong><span>{hits} aciertos de {r["valid"]} cifras · {pc(r["coverage"])} de cobertura</span></div>
        <div class="track"><span class="ok" style="width:{hits * pct:.4f}%"></span><span class="miss" style="width:{bad * pct:.4f}%"></span></div>
        <div class="flex sub"><span>{pc(r["precision"])} de acierto entre cifras · Error medio {number(r["mae"], 3)} s</span>
        <span>{r["fp"]} {"falsa alarma" if r["fp"] == 1 else "falsas alarmas"} · {r["large"]} errores ≥1 s</span></div></div>""")
    return '<div class="plots">' + head + "".join(body) + "</div>"


EXTRA = """
#clock{clip-path:none;position:static;width:100%;height:28px;margin:10px 0;accent-color:#09635b;cursor:pointer}
#trajectory{width:100%;display:block;border-radius:10px;background:#f5f8f8}
.figures{display:grid;grid-template-columns:2fr 5fr;align-items:center;gap:10px}
#lens{overflow:hidden;position:relative;aspect-ratio:1;border-radius:10px;background:#18303a}
#clip,#markers{position:absolute;max-width:none}
#markers{width:100%;height:100%;inset:0}
@media(max-width:530px){.figures{grid-template-columns:1fr}#lens{width:70%;margin:auto}}
#pick{color:#123d40;max-width:100%;border-radius:6px;background:white;border:1px solid #a4bdb8;padding:8px;font:inherit}
.distance{display:flex;gap:16px;font-size:14px;align-items:center;flex-wrap:wrap}
.distance b{display:block;font-size:22px;letter-spacing:-.02em}
#time{color:#163e3c;margin-left:auto;font-weight:650}
@media(max-width:500px){.distance{gap:10px}.distance b{font-size:18px}#time{margin:0}}
"""
SCRIPT = """
const selector = document.querySelector('#pick'), timer = document.querySelector('#clock')
const clip = document.querySelector('#clip'), markers = document.querySelector('#markers')
let targetTime = 0
clip.addEventListener('loadedmetadata',()=>{clip.currentTime=targetTime})
const fmt = x => x.toFixed(2).replace('.',',')
function redraw(){
 const values = data[selector.value]
 const index = +timer.value, val = values[index]
 const xs = values.map(v=>v.slice(0,3)).flat(), ys = values.map(v=>v.slice(3)).flat()
 const xc = (Math.min(...xs)+Math.max(...xs))/2, yc=(Math.min(...ys)+Math.max(...ys))/2
 const scale = Math.min(390/(Math.max(...xs)-Math.min(...xs)),166/(Math.max(...ys)-Math.min(...ys)))
 const mapXY = (v,j) => [215+(v[j]-xc)*scale,103+(v[j+3]-yc)*scale]
 const distance = (v,j) => Math.hypot(v[j]-v[0],v[j+3]-v[3])
 const colors=['#153c47','#b76118','#087568']
 const video = cinema[selector.value]
 targetTime = index===0 ? video.rest : video.start+0.25+0.25*index
 if (clip.dataset.seed !== selector.value) {
   clip.dataset.seed = selector.value
   clip.src='data:video/mp4;base64,' + video.video
 } else if(clip.readyState>=1) clip.currentTime=targetTime
 const left=val[0]+0.5-28, top=val[3]+0.5-28
 clip.style.cssText='width:'+14400/56+'%;height:'+25600/56+'%;left:'+(-left*100/56)+'%;top:'+(-top*100/56)+'%'
 markers.setAttribute('viewBox',[left,top,56,56].join(' '))
 markers.innerHTML=colors.map((c,j)=>'<circle cx="'+(val[j]+0.5)+'" cy="'+(val[j+3]+0.5)+'" r="'+[1.8,1.22,0.92][j]+'" fill="'+c+'" stroke="white" stroke-width="0.33"/>').join('')
 let svg=''
 for(let j=0;j<3;j++){
  const points=values.slice(0,index+1).map(v=>mapXY(v,j).join(',')).join(' ')
  const [x,y]=mapXY(val,j), [a,b]=mapXY(val,0)
  const line='<polyline points="'+points+'" fill="none" stroke="'+colors[j]+'" stroke-width="2.2" stroke-linejoin="round" opacity="0.55"/>'
  const dot='<circle cx="'+x+'" cy="'+y+'" r="'+(j===0?6:4.8)+'" stroke="white" stroke-width="1.2" fill="'+colors[j]+'"/>'
  const link='<line x1="'+a+'" y1="'+b+'" x2="'+x+'" y2="'+y+'" stroke="'+colors[j]+'" stroke-width="1.25" stroke-dasharray="3 3"/>'
  svg+=line+link+dot
 }
 document.querySelector('#trajectory').innerHTML=svg
 document.querySelector('#old').textContent=fmt(distance(val,1))+' px'
 document.querySelector('#updated').textContent=fmt(distance(val,2))+' px'
 document.querySelector('#time').textContent=index===0?'Reposo':fmt(0.25+0.25*index)+' s'
 timer.setAttribute('aria-valuetext', document.querySelector('#time').textContent)
 document.querySelector('#explain').textContent=notes[selector.value]
}
selector.addEventListener('change',redraw)
timer.addEventListener('input',redraw)
redraw()
"""


def trajectories():
    with (HERE / "Trayecto317.csv").open() as f:
        raw = list(csv.DictReader(f))
    data = {}
    for r in raw:
        seq = data.setdefault(r["seed"], [])
        assert int(r["index"]) == len(seq)
        seq.append(
            [float(r[a + b]) for b in "XY" for a in ("known", "previous", "current")]
        )
    assert len(data) == 4 and all(len(s) == 39 for s in data.values())
    return data


def generate():
    res = load("Resultado")
    audit = load("Auditoria")
    geo = load("Anatomia")["movimiento"]
    residual = load("Huella")
    codec = load("Compresion")
    pair = load("Identidad")["proofs"][0]
    identical = audit["identical"][0]
    assert identical["seed"] == pair["seed"] and identical["316"] is None
    levels = codec["levels"]
    compare_frames = "".join(
        f"<tr><td>{label}</td><td>{v['different']} de {v['frames']}</td><td>{v['max']}</td></tr>"
        for label, v in [
            ("RGB original", codec["before"]),
            *[(f"CRF {k}", levels[k]) for k in ["14", "21", "24", "27", "30"]],
        ]
    )
    movement = load("Transferencia")
    gates = audit["gates"]["main"]
    timing = audit["timing"]["main"]
    common = audit["deltas"]["main"]["shared"]
    added = audit["deltas"]["main"]["added"]
    elastic = load("Elasticidad")
    incident = next(r for r in load("Incidente") if r["arm"] == "movimiento" and r["T"])
    failure = next(r for r in audit["failures"]["fresh"] if r["key"] == incident["key"])
    assert not res["advance"]
    group = res["new"]
    primary = group["ambos"]
    old, trial = primary["244"], primary["316"]
    mobile = audit["deltas"]["motion"]
    comparisons = [
        ("Principal", primary),
        ("Examen", group["examen"]),
        ("Confirmación", group["confirmacion"]),
        ("Con movimiento", group["enMovimiento"]),
        ("Con guante", group["guante"]),
        ("Sin guante", group["sinGuante"]),
        ("7,5 a <8 s", group["7.5"]),
        ("Frontera de 8 s", group["frontera"]),
        ("Archivo", res["archive"]),
        ("Copias", audit["copies"]),
    ]
    tabs = graphs = css = ""
    for i, (title, z) in enumerate(comparisons):
        tabs += f'<input type="radio" name="view" id="view{i}" {"checked" if i == 0 else ""}><label for="view{i}">{title.replace("<", "&lt;")}</label>'
        css += f"#view{i}:checked ~ .chart{i}{{display:block}}"
        graphs += plot(z).replace('class="plots"', f'class="plots chart{i}"')
    times = ""
    for label in ["6.0", "6.5", "7.0", "7.5"]:
        row = elastic[label]
        bias = number(row["bias"], 2)
        times += f"<tr><td>{number(float(label))} a &lt;{number(float(label) + 0.5)} s</td><td>{row['n']}</td><td>{('+' if row['bias'] > 0 else '') + bias} s</td><td>{pc(row['ratio'])}</td></tr>"
    rates = elastic["main"]
    notes = {
        "26606060": "Falsa alarma. La recuperación se detuvo en el 89,75 %. Capilar 244 informó 7,94 s y 316 informó 7,92 s. Incluso con las coordenadas programadas, la red asignó a la detención una puntuación de cruce de 0,973 sobre 1.",
        "26606077": "El cruce ocurrió a los 8,12 s. La salida esperada era ≥8 s. Capilar 244 se abstuvo y 316 estimó 7,26 s, con un intervalo de 6,71 a 7,80 s que tampoco contenía el valor programado.",
        "26400073": f"El T90 programado fue {number(incident['T'], 3)} s. Capilar 316 informó {number(failure['times']['316'], 3)} s. Al imponer la trayectoria programada, la red interna todavía calculó {number(incident['knownT'], 3)} s. El adelanto persistió al corregir la posición.",
        "26306031": "En este control de la ronda anterior la recuperación se detuvo en el 89,16 %. Capilar 310 informó 6,62 s. Capilar 316 se abstuvo por desacuerdo entre las trayectorias posibles.",
    }
    head = (
        "Se midieron más casos, pero el reloj se adelantó en los más lentos"
        if trial["valid"] > old["valid"]
        else "Una trayectoria estable puede empezar fuera del centro"
    )
    assert audit["fresh"]["316"]["fp"] == 1 and not audit["fresh"]["newFP"]
    nlarge = len(audit["fresh"]["newLarge"])
    html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Capilar 316 · Posición del tejido y tiempo de recuperación</title><style>{CSS}{EXTRA}{css}</style></head>
<body><main><header><strong>CAPILAR 312–316</strong><span>Laboratorio · Videos simulados</span></header>
<h1>{head}</h1>
<p>En {old["positive"]} recuperaciones de 6 a menos de 8 segundos, los aciertos pasaron de <b>{old["hit"]} a {trial["hit"]}</b>. La proporción de aciertos entre las mediciones válidas pasó de {pc(old["precision"])} a {pc(trial["precision"])}.</p>
<p class="note"><b>Se conserva Capilar 244.</b> En las tres series nuevas, 316 mantuvo la falsa alarma de 244 y añadió {"un error de un segundo o más" if nlarge == 1 else str(nlarge) + " errores de un segundo o más"}.</p>
<section><h2>¿En qué videos acertó?</h2>{tabs}
<div class="legend"><span><i class="ok"></i>Error &lt;0,5 s</span><span><i class="miss"></i>Error ≥0,5 s</span><span><i class="empty"></i>Sin cifra válida</span></div>
{graphs}<p class="sub">Cada barra representa todas las recuperaciones de ese grupo. Se cuenta una falsa alarma si el lector da una cifra en una detención o antes de que ocurra el cruce. Los grupos se superponen. La referencia es 244 y 310 fue el experimento anterior.</p></section>
<section><h2>¿Dónde se perdió precisión?</h2>
<p>En las {common["244"]["valid"]} recuperaciones medidas por ambos lectores, el error medio bajó de {number(common["244"]["mae"], 3)} a {number(common["316"]["mae"], 3)} s. Entre las {added["valid"]} que añadió 316 hubo {added["hit"]} aciertos y un error medio de {number(added["mae"], 3)} s.</p>
<p>En las {timing["n"]} mediciones de 316, el inicio de la retirada se localizó con un error medio de {number(timing["onsetMAE"], 3)} s. En el instante final del cruce, el error llegó a {number(timing["endMAE"], 3)} s.</p>
<p class="sub">Los filtros previos enviaron al registro nuevo {gates["requested"]["events"]} de {gates["eligible"]["events"]} recuperaciones sin cifra y solo {gates["requested"]["controls"]} de {gates["eligible"]["controls"]} controles. La ausencia de alarmas en las dos series principales se refiere al lector completo.</p></section>
<section><div class="flex"><h2>¿Qué punto siguió cada lector?</h2>
<select id="pick" aria-label="Toma simulada"><option value="26400073">Relleno de 7,99 s</option><option value="26606060">Falsa alarma al 89,75 %</option><option value="26606077">Relleno de 8,12 s</option><option value="26306031">Detención en 89,16 %</option></select></div>
<p>Desliza el control desde el reposo. Los puntos muestran los centros sobre la misma imagen. Cada línea punteada marca la distancia al centro programado en ese instante.</p>
<div class="legend"><span><i style="background:#153c47"></i>Programado</span><span><i style="background:#b76118"></i>Anterior</span><span><i class="ok"></i>Nuevo</span></div>
<div class="figures"><div id="lens"><video muted playsinline preload="auto" id="clip" aria-label="Detalle del pulpejo simulado"></video><svg id="markers" aria-hidden="true"></svg></div>
<svg id="trajectory" viewBox="0 0 430 206" role="img" aria-label="Recorridos de tres centros con la misma escala en ambos ejes"></svg></div>
<input type="range" id="clock" min="0" max="38" step="1" value="31" aria-label="Tiempo después de la retirada">
<div class="distance" aria-live="polite"><span>Desvío anterior<b id="old"></b></span><span>Desvío nuevo<b id="updated"></b></span><output id="time" for="clock"></output></div>
<p id="explain"></p><p class="sub">Cuatro casos seleccionados para estudiar errores. El recorte de 56 × 56 sigue al centro programado en un fotograma cercano al tiempo seleccionado. Los puntos corresponden a las ventanas de análisis. Distancias en píxeles de la imagen de trabajo de 144 × 256. El nuevo centro se muestra aunque el lector decida conservar la cifra anterior o abstenerse.</p>
</section>
<div class="grid"><section><h2>El punto de partida</h2>
<p>En {geo["matched"]} de {geo["n"]} tomas móviles se pudieron comparar las trayectorias. La mediana de distancia inicial al centro pasó de {number(geo["oldOffset"], 2)} a <b>{number(geo["offset"], 2)} px</b>. La deriva mediana posterior de las 13 zonas fue de {number(geo["drift"], 2)} px.</p>
<p>Con movimiento, 316 incorporó {mobile["added"]["valid"]} mediciones válidas, de las que acertó {mobile["added"]["hit"]}. Retiró {mobile["removed"]["valid"]} válidas.</p></section>
<section><h2>Una pista en la huella de presión</h2>
<p>En un ensayo aparte se usó la forma del área cubierta por el operador para ajustar el centro. La mediana del error inicial pasó de <b>{number(residual["baseline"]["median"], 2)} a {number(residual["estimated"]["median"], 2)} px</b> en {residual["test"]} de 96 manos con medición disponible.</p>
<p class="sub">Se usó una toma quieta por mano. Al probar con movimiento en otra campaña, el reloj interno con la huella acertó {movement["print"]["hits"]} de {movement["positive"]} veces. El registro anterior acertó {movement["previous"]["hits"]}. Esta prueba exploratoria quedó fuera de 316.</p></section></div>
<section><h2>Dos desenlaces, un archivo idéntico</h2>
<p>En uno de 1.152 pares, una recuperación de {number(float(pair["T"]), 2)} s y una detención en {number(100 * (1 - float(pair["ceiling"])), 2)} % produjeron exactamente los mismos bytes. Capilar 316 se abstuvo en los dos casos. Ambas tomas cuentan en el examen.</p>
<div class="grid"><div><table><tr><th>Imagen</th><th>Cuadros distintos</th><th>Máx.</th></tr>{compare_frames}</table></div>
<div><p>Antes de comprimir, las imágenes empezaron a diferir a los {number(codec["before"]["first"], 2)} s desde la retirada. La diferencia máxima fue de un nivel entre 256 posibles por canal.</p>
<p class="sub">Se repitió la codificación del mismo par con diferentes ajustes de calidad en H.264. La tabla muestra el máximo cambio de un canal. El examen usó CRF 27. Es un ejemplo de pérdida de información en el simulador. No establece un ajuste recomendado para el iPhone.</p></div></div></section>
<section><h2>¿Cuánto cambia el reloj al retrasar la misma señal?</h2>
<p>Al cambiar la velocidad de {rates["n"]} perfiles de recuperación, la diferencia mediana esperada fue {number(rates["actual"], 2)} s. El reloj neuronal interno cambió {number(rates["inferred"], 2)} s. Se muestran también perfiles en los que el lector final se abstiene.</p>
<table><tr><th>T90 simulado</th><th>Perfiles</th><th>Sesgo</th><th>Respuesta</th></tr>{times}</table>
<p class="sub">Sesgo negativo significa que el reloj se adelanta en promedio. La respuesta es la mediana de la proporción del cambio esperado que refleja la red. Se modificó el eje temporal del perfil completo. Es una prueba de sensibilidad, sin aislar perfusión, cámara y movimiento.</p></section>
<footer><span>Uso de investigación · Sin validación clínica</span><span>T90 desde la retirada · Límite de salida ≥8 s</span></footer></main>
<script>const data={json.dumps(trajectories())},notes={json.dumps(notes)},cinema={json.dumps(load("Visor"))}
{SCRIPT}</script></body></html>"""
    (HERE / "Capilar316.html").write_text(html + "\n")


if __name__ == "__main__":
    generate()

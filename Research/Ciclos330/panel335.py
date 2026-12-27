"""Panel local de auditoría. Se genera sin enviar datos y funciona sin red."""

import json
from pathlib import Path

from directa335 import direct

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / (name + ".json")).read_text())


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


EXTRA = """
#clock{clip-path:none;position:static;width:100%;height:30px;margin:2px 0 8px;accent-color:#076259;cursor:pointer}
#curve{width:100%;height:62px;display:block;margin:12px 0 0;background:#eff5f2;border-radius:6px}
button,select{border-radius:8px;background:white;font:600 14px/1.25 -apple-system,Arial,sans-serif;color:#175958;border:1px solid #b7cfca;padding:10px;cursor:pointer;max-width:100%}
button:disabled{opacity:.52;cursor:default}
button:hover:enabled,select:hover{background:#eff8f6}
.films{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.monitor{border-radius:9px;background:#142a33;height:clamp(186px,31vw,315px);margin:8px 0;position:relative}
.monitor>*{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:contain}
.monitor svg{pointer-events:none}
#overlay{font-size:13px;padding:6px 9px}
.films span{display:block;font-weight:600;color:#125e56}
.films #right{color:#874817}

.top{background:#133f40;color:white;padding:22px 24px;border-radius:14px}
.top small{color:#bee5da}.top .grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.top strong{font-size:clamp(21px,4vw,33px);display:block;letter-spacing:-.03em}
.top p{font-size:15px;color:#e3f4f2;margin:14px 0 0;max-width:880px}
.monitor{height:clamp(158px,29vw,270px)}
#diff{margin:18px 0 5px;padding:10px 12px;border-radius:9px;background:#eef5f3;color:#19483f;font-size:14px}
a{color:#096358} .buttons{display:flex;flex-wrap:wrap;gap:7px} .buttons button{padding:8px 10px}
#films small{display:block}.films div{min-width:0}
@media(max-width:560px){.top{padding:16px}.top .grid{gap:6px}.top small{font-size:12px}.top strong{font-size:20px}.films span{min-height:46px;font-size:14px}#pick{width:100%}.films small{font-size:12px}button{font-size:13px}}
"""


def plot(z):
    a = z["334"]
    head = f'<p class="sub">{a["positive"]} recuperaciones · {a["controls"]} controles · {a["hands"]} manos simuladas</p>'
    body = []
    for k in ("244", "316", "328", "334", "334R"):
        if k not in z:
            continue
        r = z[k]
        hits = r["joint"]
        pct = 100 / r["positive"]
        bad = r["valid"] - hits
        mae = number(r["mae"], 3) if r["mae"] is not None else "—"
        body.append(f"""<div class="row"><div class="flex"><strong>Capilar {k}</strong><span>{hits} aciertos conjuntos · {r["valid"]} lecturas de {r["positive"]} ({pc(r["coverage"])})</span></div>
<div class="track"><span class="ok" style="width:{hits * pct:.4f}%"></span><span class="miss" style="width:{bad * pct:.4f}%"></span></div>
<div class="flex sub"><span>{r["hit"]} tiempos con error &lt;0,5 s · Error medio absoluto {mae} s</span>
<span>{r["under"] + r["over"]} de lado erróneo · {r["ambiguous"]} inciertas · FP {r["fp"]}</span></div></div>""")
    return '<div class="plots">' + head + "".join(body) + "</div>"


PLAYER = """
<section>
<div class="flex"><h2>¿En qué cuadro se distinguen?</h2>
<select id="pick" aria-label="Comparación de videos"><option value="alarma">01 · Falsa alarma con luz y movimiento</option><option value="tiempo">02 · Mismo dedo, 7,70 y 8,30 s</option><option value="acierto">03 · Cruce y detención con cambio de luz</option></select></div>
<p class="sub" id="story"></p>
<div class="films" id="films">
<div><span id="left"></span><div class="monitor"><video muted playsinline preload="auto" id="a" aria-label="Simulación A"></video></div><small id="va"></small><small id="wa"></small></div>
<div><span id="right"></span><div class="monitor"><video muted playsinline preload="auto" id="b" aria-label="Simulación B"></video></div><small id="vb"></small><small id="wb"></small></div>
</div>
<div id="diff" class="flex"><strong id="sec"></strong><span id="count"></span></div>
<svg id="curve" viewBox="0 0 900 62" preserveAspectRatio="none" aria-label="Número de píxeles diferentes en cada instante"><path id="path" fill="#68b3a1"/><line id="marker" stroke="#aa511c" stroke-width="3" y1="0" y2="62"/><line id="needle" stroke="#113f3f" stroke-width="4" y1="0" y2="62"/></svg>
<input type="range" id="clock" min="0" max="297" value="240" aria-label="Cuadro desde la retirada">
<div class="buttons"><button id="prev" aria-label="Retroceder un cuadro">−1</button><button id="next" aria-label="Avanzar un cuadro">+1</button><button id="eight">8 s</button><button id="first">Primera diferencia</button><button id="peak">Máxima diferencia</button></div>
<p class="sub">El tiempo parte de la retirada programada. La curva verde cuenta píxeles distintos tras decodificar los dos videos, con escala propia para cada par. La línea naranja marca la primera diferencia. Un cambio de un solo nivel de color ya cuenta. El códec también puede introducir diferencias.</p>
<small>Ejemplos sintéticos elegidos por su desenlace. Los resultados al pie de cada video usan la secuencia completa hasta 9,9 s. Mover el control solo cambia el cuadro visible.</small>
</section>
<script>
(()=>{
const s=__SAMPLES__,id=k=>document.getElementById(k),clock=id('clock'),vids=['a','b'].map(id);
let d;
const stories={alarma:'Las dos grabaciones son idénticas hasta los 8,27 s. A la derecha el tejido nunca llega al 90 %. A la izquierda sí llega, aunque ambos lectores sitúan el cruce demasiado pronto.',tiempo:'La trayectoria más lenta cruza después de 8 s. Comparar solo los errores de tiempo oculta que el lector puede quedar al lado equivocado del límite.',acierto:'El motor anterior se abstuvo. En este ejemplo, las dos variantes nuevas recuperaron la lectura y descartaron la detención.'};
function jump(v){
 clock.value=Math.max(0,Math.min(297,v));
 const n=+clock.value,x=900*n/297;
 id('sec').textContent=(n/30).toFixed(2).replace('.',',')+' s desde la retirada';
 id('count').textContent=d.changed[n]?d.changed[n].toLocaleString('es-CL')+' píxeles distintos':'Cuadros idénticos';
 for(const k of ['x1','x2'])id('needle').setAttribute(k,x);
 for(const film of vids)if(film.readyState>=1)film.currentTime=(d.start+n+.25)/30;
 id('prev').disabled=n===0;id('next').disabled=n===297;
}
function load(){
 const k=id('pick').value;d=s[k];id('story').textContent=stories[k];
 const top=Math.max(...d.changed);
 id('path').setAttribute('d','M0 62 '+d.changed.map((m,j)=>'L'+(900*j/297)+' '+(62-58*m/top)).join(' ')+' L900 62Z');
 for(const key of ['x1','x2'])id('marker').setAttribute(key,900*d.first/297);
 d.films.forEach((f,i)=>{
   const film=vids[i]; id(i?'right':'left').textContent=f.truth;
   id('v'+film.id).textContent='334 · '+f.v;id('w'+film.id).textContent='334R · '+f.w;
   film.onloadedmetadata=()=>jump(+clock.value);
   film.src='data:video/mp4;base64,'+f.movie;
 });
 jump(240);
}
id('first').onclick=()=>jump(d.first);id('peak').onclick=()=>jump(d.changed.indexOf(Math.max(...d.changed)));
id('prev').onclick=()=>jump(+clock.value-1);id('next').onclick=()=>jump(+clock.value+1);id('eight').onclick=()=>jump(240);
clock.oninput=()=>jump(+clock.value);id('pick').onchange=load;load();
})();
</script>
"""


def main():
    original = load("Resultado335")
    confirmation = load("Confirmacion334")
    balance = load("Balance335")
    assert not original["advance"] and confirmation["replicated"]
    tests = original["new"]
    sets = [
        ("Réplica H.264", confirmation["mp4"]),
        ("Réplica RGB", confirmation["rgb"]),
        ("Examen inicial", confirmation["exploratorio"]),
        ("Luz y movimiento", tests["ambos"]),
        ("Con guante", tests["gloveTrue"]),
        ("Sin guante", tests["gloveFalse"]),
        ("Pares 7,7 y 8,3", tests["reto"]),
    ]
    selectors = "".join(
        f"#view{j}:checked~.charts>.plots:nth-child({j + 1})" + "{display:block}"
        for j, _ in enumerate(sets)
    )
    labels = "".join(
        f'<input type="radio" name="group" id="view{j}" {"checked" if not j else ""}><label for="view{j}">{k}</label>'
        for j, (k, z) in enumerate(sets)
    )
    graphs = "".join(plot(z) for k, z in sets)
    movie = PLAYER.replace("__SAMPLES__", (HERE / "Casos335.json").read_text())
    rows = []
    for fmt, k in (("H.264", "mp4"), ("RGB", "rgb")):
        r = balance[k]
        for tag in ("244", "334R"):
            a = r["late"][tag]
            rows.append(
                f"<tr><td>{fmt} · {tag}</td><td>{a['read']}</td><td>{a['side']}</td><td>{a['definite'] - a['side']}</td><td>{a['read'] - a['definite']}</td></tr>"
            )
    html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; media-src data:; img-src data:; base-uri 'none'; form-action 'none'">
<title>Capilar 334R · La frontera de ocho segundos</title><style>{CSS}{EXTRA}{selectors}</style></head>
<body><main><header><strong>CAPILAR &nbsp; 330–334</strong><span>Laboratorio · Simulación</span><a href="#camera">Abrir resumen del iPhone ↓</a></header>
<h1>¿El pulpejo recuperó el color antes de los ocho segundos?</h1>
<p>Comparamos el lector de referencia 244, el experimental 334 y su revisión 334R. Medimos el tiempo hasta recuperar el 90 % del cambio de color a partir de la retirada del dedo que presiona.</p>
<div class="top"><div class="grid"><div><small>Lecturas en H.264</small><strong>18 → 23</strong></div><div><small>Error medio</small><strong>0,154 s</strong></div><div><small>Falsas alarmas</small><strong>0 de 96</strong></div></div>
<p>En 96 recuperaciones nuevas, 334R añade cinco lecturas y conserva las 18 anteriores. De las 23, acierta tanto el tiempo como el lado del límite en 15. El error absoluto medio anterior era de 0,244 s.</p></div>
<p class="note">La mayor dificultad está en las 48 recuperaciones que tardaron al menos 8 s. Solo 4 quedaron correctamente clasificadas en H.264. El motor habitual de la app sigue intacto.</p>
{movie}
<section><h2>Qué acierta cada lector</h2>
<p>Un acierto conjunto exige un error menor de medio segundo y acertar si la recuperación ocurrió antes de 8 s o a partir de ahí. El gráfico incluye todas las recuperaciones de cada grupo.</p>
{labels}
<div class="legend"><span><i class="ok"></i>Acierto conjunto</span><span><i class="miss"></i>Otra lectura, incluidas inciertas</span><span><i class="empty"></i>Sin lectura válida</span></div>
<div class="charts">{graphs}</div>
<p class="sub">FP cuenta las falsas alarmas, incluidas las decisiones prematuras. Las lecturas inciertas cuentan para el error temporal con su estimación interna. En la app de investigación solo se indicaría que el lado es incierto.</p>
<p class="sub">La primera versión generó una alarma en el examen inicial. A partir de ese hallazgo se diseñó 334R. Su evaluación independiente está en las dos pestañas de réplica. Ambas muestran las mismas escenas en dos formatos. RGB conserva la imagen simulada antes del códec.</p></section>
<section><h2>Cuando el T90 real simulado es ≥8 s</h2>
<p>De 48 recuperaciones por formato, estas son las que reciben una lectura y cómo se clasifican.</p>
<table><thead><tr><th>Lector</th><th>Leídas</th><th>≥8 s<br>correcto</th><th>&lt;8 s<br>error</th><th>Lado<br>incierto</th></tr></thead><tbody>{"".join(rows)}</tbody></table>
<p class="sub">El resto de las 48 queda sin lectura. Una falsa alarma significa afirmar un cruce inexistente o prematuro. Subestimar una recuperación real es otro error y se cuenta por separado.</p></section>
{direct()}
<footer><span>Investigación técnica · Sin validación clínica</span><span>Funciona sin conexión</span></footer></main></body></html>"""
    (HERE / "Capilar334.html").write_text(html + "\n")


if __name__ == "__main__":
    main()

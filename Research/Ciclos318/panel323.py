"""Panel local de auditoría. Se genera sin enviar datos y funciona sin red."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / (name + "323.json")).read_text())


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
    a = z["322"]
    head = f'<p class="sub">{a["positive"]:,} recuperaciones · {a["controls"]:,} controles · {a["hands"]:,} manos simuladas</p>'.replace(
        ",", "."
    )
    body = []
    for k in ("244", "316", "322"):
        r = z[k]
        hits = r["hit"]
        pct = 100 / r["positive"]
        bad = r["valid"] - hits
        body.append(f"""<div class="row"><div class="flex"><strong>Capilar {k}</strong><span>{hits} aciertos de {r["valid"]} cifras válidas · {pc(r["coverage"])} de cobertura</span></div>
        <div class="track"><span class="ok" style="width:{hits * pct:.4f}%"></span><span class="miss" style="width:{bad * pct:.4f}%"></span></div>
        <div class="flex sub"><span>{pc(r["precision"])} de acierto entre cifras válidas · Error absoluto medio {number(r["mae"], 3)} s</span>
        <span>{r["fp"]} {"falsa alarma" if r["fp"] == 1 else "falsas alarmas"} · {r["large"]} errores ≥1 s</span></div></div>""")
    return '<div class="plots">' + head + "".join(body) + "</div>"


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
.badge{border-radius:6px;padding:5px 9px;background:#fcede0;color:#773c0e;font-weight:600}
.buttons{display:flex;align-items:center;gap:7px;flex-wrap:wrap}
#delay{color:#0b6258;font-weight:600}
h2{margin-bottom:8px}
section .flex h2{margin:0}
.hero{max-width:80ch;font-size:18px}
em{font-style:normal;color:#0c655c;font-weight:600}
@media(max-width:530px){.films{font-size:13px;gap:8px}.films strong{display:block;min-height:40px}button{font-size:13px;padding:8px}.hero{font-size:16px}#pick{width:100%}.grid section{min-width:0}}
"""
SCRIPT = """const samples=JSON.parse(document.getElementById('bank').textContent);
const byId=id=>document.getElementById(id);
const films=[byId('a'),byId('b')];
const slider=byId('clock');
const fmt=(n,d=2)=>n.toFixed(d).replace('.',',');
let sample,targetTime=0,layer=1;
function draw(){
 let step=null;
 films.forEach((_,i)=>{
   const z=sample.tracks[i];
   const box=byId('zones'+i);
   box.replaceChildren();
   const j=Math.round((+slider.value/30-z.onset-.50)*4);
   if(j<0||j>37||!layer)return;
   step=.5+.25*j;
   const points=layer===2?z.target[j]:z.xy[j];
   for(const [x,y] of points){
     const circle=document.createElementNS('http://www.w3.org/2000/svg','circle');
     for(const [k,v] of Object.entries({cx:x+.5,cy:y+.5,r:1.95,stroke:layer===2?'#ffe6a3':'#70f8dd','stroke-width':1.05,fill:'#0004'}))circle.setAttribute(k,v);
     box.append(circle);
   }
 });
 byId('overlay').textContent=layer===1?'Ver posición simulada':layer===2?'Ocultar zonas':'Mostrar zonas';
 if(!sample.tracks[0].target&&layer===1)byId('overlay').textContent='Ocultar zonas';
 byId('track').textContent=layer===0?'Zonas ocultas':step===null?'Fuera de las 38 ventanas de seguimiento':(layer===2?'Referencia del simulador':'13 zonas del lector')+' · Ventana de '+fmt(step)+' s';
}
byId('overlay').onclick=()=>{layer=(layer+1)%(sample.tracks[0].target?3:2);draw()};
function seek(t){
 const idx=Math.max(0,Math.min(sample.maxdiff.length-1,Number(t)));
 slider.value=idx;
 targetTime=(idx+0.35)/30;
 for(const v of films) if(v.readyState>=1)v.currentTime=targetTime;
 byId('mark').setAttribute('x1',idx+0.5);byId('mark').setAttribute('x2',idx+0.5);
 byId('delay').textContent=fmt(idx/30-sample.clips[0].onset)+' s desde la retirada';
 byId('diff').textContent='Fotograma '+(idx+1)+' · Diferencia máxima '+sample.maxdiff[idx]+' / 255';
 draw();
}
function choose(mode){
 const x=sample=samples[mode];
 layer=1;
 const fp=mode==='alarma';
 const d=x.maxdiff,n=d.length,m=Math.max(1,...d);
 byId('real').textContent='Cruce a los '+fmt(x.T)+' s';
 byId('stop').textContent='Se detuvo al '+fmt(x.stop*100)+' %';
 byId('left').textContent=fp?'Capilar indicó '+fmt(x.clips[0].time)+' s':'Sin cifra';
 byId('right').textContent=fp?'Capilar indicó '+fmt(x.clips[1].time)+' s':'Sin cifra';
 byId('explain').textContent=fp?'Con movimiento, estos videos empiezan a diferir a los 7,73 s de la retirada. El lector evaluó 9,9 s y asignó casi el mismo tiempo a ambos.':'Dos desenlaces para la misma mano. El segundo pase de compresión H.264 elimina toda diferencia entre los clips. Aquí se estimó la retirada a partir del video.';
 byId('ab').textContent=x.n+' de '+n+' fotogramas diferentes · '+(x.clips[0].sha===x.clips[1].sha?'Archivos idénticos':'Archivos distintos');
 slider.max=n-1;
 const svg=byId('curve');svg.setAttribute('viewBox','0 0 '+n+' 44');
 byId('plotD').setAttribute('d',d.map((v,i)=>'M'+(i+0.5)+' 43V'+(43-41*v/m)).join(''));
 const crossing=(x.T+x.clips[0].onset)*30;
 byId('t90').setAttribute('x1',crossing);byId('t90').setAttribute('x2',crossing);
 films.forEach((v,i)=>{v.src='data:video/mp4;base64,'+x.clips[i].video;v.load()});
 const first=d.findIndex(v=>v>0);
 byId('first').disabled=first<0;
 byId('first').onclick=()=>seek(first);
 byId('peak').disabled=first<0;
 byId('peak').onclick=()=>seek(d.indexOf(m));
 seek(Math.round(crossing));
}
films.forEach(v=>v.onloadedmetadata=()=>{v.currentTime=targetTime});
slider.oninput=()=>seek(+slider.value);
byId('pick').onchange=e=>choose(e.target.value);
byId('prev').onclick=()=>seek(+slider.value-1);
byId('next').onclick=()=>seek(+slider.value+1);
choose('alarma');"""


def panel():
    report = load("Resultado")
    groups = report["new"]
    assert not report["advance"]
    media = load("Visor")
    for kind in ("original", "recomprimido"):
        media[kind].update(T=media["T"], stop=media["stop"])
    clips = {
        "alarma": load("Ejemplo"),
        **{k: media[k] for k in ("original", "recomprimido")},
    }
    for k, tracks in load("Zonas").items():
        clips[k]["tracks"] = tracks
    chart = json.dumps(clips, separators=(",", ":"), allow_nan=False)
    tabs = [
        ("ambos", "6 a <8 s"),
        ("examen", "Examen"),
        ("confirmacion", "Confirmación"),
        ("base", "Contraste base"),
        ("alto", "Contraste alto"),
        ("enMovimiento", "Con movimiento"),
        ("guante", "Con guante"),
        ("sinGuante", "Sin guante"),
        ("frontera", "7,5 a <8,5 s"),
    ]
    panes = [(label, groups[k]) for k, label in tabs] + [
        ("Archivo", report["archive"]),
        ("Copias", report["allCopies"]),
    ]
    buttons = "".join(
        f'<input type="radio" name="view" id="view{i}" {"checked" if not i else ""}><label for="view{i}">{label}</label>'
        for i, (label, _) in enumerate(panes)
    )
    views = "".join(
        f'<div class="p{i}">{plot(z)}</div>' for i, (_, z) in enumerate(panes)
    )
    styles = "".join(
        f"#view{i}:checked ~ .p{i} .plots{{display:block}}" for i in range(len(panes))
    )
    profile = load("Perfiles")["primary"]
    arms = [
        ("316", "316"),
        ("0", "Control"),
        ("1", "Dos velocidades"),
        ("2", "Con recompresión"),
        ("3", "Con penalización"),
        ("322", "322 combinado"),
    ]
    clocks = "".join(
        f"<tr><td>{name}</td><td>{profile[k]['hit']}</td><td>{number(profile[k]['mae'], 3)}</td><td>{number(profile[k]['lateBias'], 3)}</td></tr>"
        for k, name in arms
    )
    contrast = load("Contraste")
    diff = contrast["example"]
    audit = load("Auditoria")
    pairs = json.loads((HERE / "Pares320.json").read_text())
    raw = load("SinPerdida")
    rows = ""
    for title, sample in [
        ("RGB sin pérdida", raw),
        ("MP4", pairs["original"]),
        ("Dos pases", pairs["recomprimido"]),
    ]:
        arms = [sample[k] for k in ("316", "322")]
        rows += (
            f"<tr><td>{title}</td>"
            + "".join(f"<td>{pc(p['response'])}</td>" for p in arms)
            + "".join(f"<td>{number(p['mae'], 3)}</td>" for p in arms)
            + "</tr>"
        )
    parts = report["change"]["precision"]["interval"]
    pilot = json.loads((HERE / "PilotoRGB.json").read_text())
    capture = ""
    for model in ("244", "316", "322"):
        for k, fmt in (("mp4", "MP4"), ("rgb", "RGB")):
            p = pilot[model][k]
            capture += f"<tr><td>{model} · {fmt}</td><td>{p['valid']}/96</td><td>{p['hit']}</td><td>{number(p['mae'], 3)}</td><td>{p['fp']}</td></tr>"
    extra = pilot["322"]
    change = "Se cumplieron" if extra["meets"] else "No se cumplieron"
    text = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Capilar 322 · Evaluación del T90</title><style>{CSS}{EXTRA}{styles}</style></head>
<body><main>
<header><strong>CAPILAR &nbsp; / &nbsp; 318–322</strong><span>Laboratorio de video simulado</span><span class="badge">Se mantiene 244</span></header>
<h1>¿El pulpejo alcanzó el 90 %?</h1>
<p class="hero">Capilar 322 dio cinco mediciones válidas más en las dos series de 6 a 8 segundos. Acertó una vez menos y confirmó una recuperación que se había detenido.</p>
<section>
<div class="flex"><h2>Dos desenlaces en la misma mano</h2>
<select aria-label="Par de videos" id="pick"><option value="alarma">Falsa alarma con movimiento</option><option value="original">Compresión · Primer pase</option><option value="recomprimido">Compresión · Segundo pase</option></select></div>
<p id="explain"></p>
<div class="films">
<div><strong id="real"></strong><div class="monitor"><video id="a" aria-label="Recuperación simulada" muted playsinline preload="auto"></video><svg id="zones0" viewBox="0 0 144 256" aria-hidden="true"></svg></div><span id="left"></span></div>
<div><strong id="stop"></strong><div class="monitor"><video id="b" aria-label="Detención simulada" muted playsinline preload="auto"></video><svg id="zones1" viewBox="0 0 144 256" aria-hidden="true"></svg></div><span id="right"></span></div>
</div>
<div class="flex" style="margin-top:12px"><span class="sub" id="track"></span><button id="overlay">Ver posición simulada</button></div>
<svg id="curve" preserveAspectRatio="none" role="img" aria-label="Diferencia RGB máxima entre los videos por fotograma"><path id="plotD" stroke="#298371" stroke-width="1"/><line id="t90" stroke="#b76622" stroke-width="2" stroke-dasharray="3 2" y1="0" y2="44"/><line id="mark" stroke="#102c39" stroke-width="1.2" y1="0" y2="44"/></svg>
<input aria-label="Avanzar los dos videos por fotograma" id="clock" type="range" min="0" step="1">
<div class="flex"><span id="delay"></span><span id="diff" class="sub"></span></div>
<p class="sub">En verde, la diferencia máxima de un canal RGB en toda la imagen. Cada par usa su propia escala. La línea naranja marca el T90 programado del primer video.</p>
<div class="buttons"><button id="prev" aria-label="Fotograma anterior">−1</button><button id="next" aria-label="Fotograma siguiente">+1</button><button id="first">Primera diferencia</button><button id="peak">Máxima diferencia</button></div>
<p class="sub" id="ab"></p>
<details><summary>¿Qué indican los círculos?</summary><p>Se agrupan 127 muestras del pulpejo en 13 zonas. Se muestra el centro de cada zona en la ventana de análisis más cercana, cada 0,25 s desde 0,5 hasta 9,75 s tras la retirada estimada. En la falsa alarma puedes alternar entre el registro del lector y la referencia aproximada a partir del movimiento conocido del simulador. La desviación mediana fue de 0,88 píxeles en el cruce y de 0,86 en la detención sobre una cuadrícula de 144 × 256.</p></details>
</section>
<section>
<h2>¿Cuántas recuperaciones se midieron bien?</h2>
<p>Selecciona un grupo. La barra representa todas las recuperaciones programadas. Las falsas alarmas se cuentan aparte.</p>
{buttons}
<div class="legend"><span><i class="ok"></i>Error &lt;0,5 s</span><span><i class="miss"></i>Error ≥0,5 s</span><span><i class="empty"></i>Sin cifra válida</span></div>
{views}
<p class="sub">Una cifra es válida si se había producido el cruce al decidir. La cobertura divide las cifras válidas por todas las recuperaciones. Cada mano aporta varios videos. Las copias son pruebas de perturbación sobre material previo.</p>
</section>
<div class="grid">
<section><h2>Al dar una cifra nueva</h2>
<p>En las dos series principales, 322 admitió siete tomas adicionales. Acertó en una, se desvió al menos medio segundo en cinco y dio una falsa alarma. También retiró una medición acertada.</p>
<p>En las 205 recuperaciones que ambos midieron, el error medio bajó de 0,201 a 0,197 s. En las seis adicionales válidas fue <strong>0,691 s</strong>.</p>
<p class="note">La proporción de aciertos entre cifras válidas bajó 2,7 puntos. Al reponderar por mano, el intervalo central del 95 % del cambio fue de {number(parts[0] * 100)} a {number(parts[1] * 100)} puntos.</p>
</section>
<section><h2>Al distinguir el final</h2>
<p>En la falsa alarma de arriba, 29 de 38 ventanas temporales eran iguales. Las últimas nueve sí cambiaron. La red asignó {number(diff["pEvent"], 3)} al cruce y {number(diff["pControl"], 3)} a la detención.</p>
<p>Al intercambiar las señales entre ambos videos, las 13 zonas aportaron {number(diff["zonas"] * 100, 2)} puntos de separación. Las referencias aportaron {number(diff["testigos"] * 100, 2)} y los gradientes espaciales {number(diff["momentos"] * 100, 2)}.</p>
<p class="sub">Descomposición exploratoria de la puntuación interna. Las combinaciones de señales permiten estudiar la red sin atribuir causas fisiológicas.</p></section>
</div>
<section><h2>El reloj interno antes de filtrar</h2>
<p>Se comparan los mismos 760 perfiles recuperados en las dos series principales. El sesgo corresponde a los 191 de 7,5 a menos de 8 s. Una cifra negativa indica que el reloj se adelanta.</p>
<table><thead><tr><th>Redes</th><th>Aciertos</th><th>Error medio (s)</th><th>Sesgo tardío (s)</th></tr></thead><tbody>{clocks}</tbody></table>
<p class="sub">Las cuatro variantes intermedias usan dos redes cada una. El reloj 322 combina las seis de las últimas tres variantes. Este análisis incluye estimaciones que el lector descarta.</p>
</section>
<section><h2>¿Cuánto cambia el reloj si cambia la velocidad?</h2>
<p>En 24 manos usadas para seleccionar las redes se modificó la duración manteniendo cámara, luz y movimiento. Una respuesta del 100 % reproduce el cambio completo. El error medio se expresa en segundos.</p>
<table><thead><tr><th>Entrada</th><th>Respuesta<br>316</th><th>Respuesta<br>322</th><th>Error<br>316</th><th>Error<br>322</th></tr></thead><tbody>{rows}</tbody></table>
<p class="sub">La comparación RGB se añadió después del examen. El estudio de compresión completo incluyó 192 pares. Uno quedó visualmente idéntico tras el primer pase y dos tras el segundo.</p></section>
<section><h2>¿Qué cambia si se conserva el color sin pérdida?</h2>
<p>Con RGB sin pérdida, el lector 322 se abstuvo en la falsa alarma del visor. Para evitar depender de ese ejemplo, se generaron 96 manos nuevas tras el examen. Cada formato se probó con las mismas 96 recuperaciones y 96 detenciones.</p>
<table><thead><tr><th>Lector</th><th>Cifras válidas</th><th>Aciertos</th><th>Error (s)</th><th>Alarmas</th></tr></thead><tbody>{capture}</tbody></table>
<p>Con RGB, 322 ganó {extra["gained"]} aciertos y perdió {extra["lost"]} en comparación con los mismos casos en MP4. {change} los criterios del piloto. Ambos formatos conservan los mismos tiempos programados.</p>
<p class="sub">En esta prueba, MP4 significa H.264 con pérdida y RGB significa H.264 RGB sin pérdida. Los dos se guardaron en contenedores MP4. Se verificó la igualdad del RGB decodificado con la entrada del codificador. El piloto es exploratorio y se presenta aparte del examen principal.</p></section>
<section><h2>Decisión de la ronda</h2>
<p>En la serie de frontera, 322 indicó menos de 8 s en 11 de las 17 recuperaciones medidas que realmente tardaron al menos 8 s. En una de ellas, una toma de 8,12 s recibió una cifra de 7,34 s donde 244 se abstuvo.</p>
<p><strong>Se conserva Capilar 244.</strong> Los controles de seguridad se fijaron antes del examen. Las 48.096 filas incluyen 2.304 videos nuevos, 44.736 tomas archivadas y 1.056 copias. Se repitieron {audit["parity"]["n"]} lecturas directas de MP4.</p></section>
<footer><strong>Capilar · Investigación en simulación</strong><span>Sin validación clínica · Funciona sin conexión</span></footer>
</main><script type="application/json" id="bank">{chart}</script><script>{SCRIPT}</script></body></html>"""
    (HERE / "Capilar322.html").write_text(text + "\n")


if __name__ == "__main__":
    panel()

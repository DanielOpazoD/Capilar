"""Panel local de auditoría. Se genera sin enviar datos y funciona sin red."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / (name + "329.json")).read_text())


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
    a = z["328"]
    head = f'<p class="sub">{a["positive"]:,} recuperaciones · {a["controls"]:,} controles · {a["hands"]:,} manos simuladas</p>'.replace(
        ",", "."
    )
    body = []
    for k in ("244", "316", "328"):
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
 const label=(v)=>v==null?'Sin cifra':fmt(v)+' s';
 const d=x.maxdiff,n=d.length,m=Math.max(1,...d);
 byId('real').textContent='Cruce a los '+fmt(x.T)+' s';
 byId('stop').textContent='Se detuvo al '+fmt(x.stop*100)+' %';
 byId('left').textContent='H.264 · '+label(x.clips[0].time);
 byId('right').textContent='H.264 · '+label(x.clips[1].time);
 byId('directA').textContent='RGB · '+label(x.clips[0].direct);
 byId('directB').textContent='RGB · '+label(x.clips[1].direct);
 byId('explain').textContent={alarma:'En la derecha, 328 confirmó un cruce inexistente. Al repetir el análisis antes de comprimir, se abstuvo en ese control y mantuvo el cruce real de la izquierda.',igual:'Los 38 perfiles de color del lector son idénticos en ambos videos. La primera diferencia aparece a los 9,93 s, fuera del plazo. El RGB previo a la compresión sí permitió distinguirlos.',acierto:'En este caso ocurrió lo contrario. Al leer el archivo H.264 se recuperó una cifra correcta que se perdió con RGB. Ambas entradas rechazaron la detención.'}[mode];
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
    from directa329 import direct

    report = load("Resultado")
    groups = report["new"]
    extra = load("Frontera")
    assert not report["advance"]
    chart = json.dumps(load("Visor"), separators=(",", ":"), allow_nan=False)
    tabs = [
        ("examen", "6 a <8 s"),
        ("guanteTrue", "Con guante"),
        ("guanteFalse", "Sin guante"),
        ("luz", "Luz variable"),
        ("movimiento", "Movimiento"),
        ("frontera", "7,5 a <8,5 s"),
        ("mp4", "H.264"),
        ("rgb", "RGB"),
        ("hevc", "HEVC"),
        ("yuv444", "4:4:4"),
    ]
    panes = [(label, groups[k]) for k, label in tabs] + [
        ("Extra H.264", extra["mp4"]),
        ("Extra RGB", extra["rgb"]),
        ("Histórico", report["archive"]),
        ("Copias", report["copies"]),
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

    rows = ""
    signals = json.loads((HERE / "CodecSenal.json").read_text())
    for tag, kind in (
        ("mp4", "H.264"),
        ("rgb", "RGB"),
        ("hevc", "HEVC"),
        ("yuv444", "H.264 4:4:4"),
    ):
        z = groups[tag]["244"]
        rows += f"<tr><td>{kind}</td><td>{z['valid']}/96</td><td>{z['hit']}</td><td>{number(z['mae'], 3)} s</td><td>{z['fp']}</td><td>{signals[tag]['afterHalf']}</td></tr>"
    ta, tb = extra["mp4"]["244"], extra["rgb"]["244"]
    text = f"""<!doctype html>
<html lang="es"><head><meta charset="UTF-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; media-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Capilar 328 · Cámara y T90</title><style>{CSS}{EXTRA}{styles}
#directA,#directB{{font-size:.92em;font-weight:500;color:#445d69}}
.scroll{{overflow-x:auto}}.scroll table{{min-width:400px}}
</style></head>
<body><main>
<header><strong>CAPILAR &nbsp; / &nbsp; 324–328</strong><span>Investigación · Video simulado</span><span class="badge">Se conserva 244</span></header>
<h1>¿Qué señal se pierde al guardar el video?</h1>
<p class="hero">Con las mismas 96 manos y el mismo lector, conservar el color antes de comprimir permitió acertar <em>32 recuperaciones frente a 22</em>. El error medio de las cifras aumentó de 0,215 a 0,241 s.</p>
<p class="note">El lector experimental 328 dio una falsa alarma cerca de los 8 segundos. El motor habitual de la app se mantiene. Explora los casos seleccionados y luego los resultados de todas las tomas.</p>
<section>
<div class="flex"><h2>Dos desenlaces en la misma mano</h2>
<select aria-label="Par de videos" id="pick"><option value="alarma">01 · Falsa alarma</option><option value="igual">02 · Señal perdida</option><option value="acierto">03 · Acierto con H.264</option></select></div>
<p id="explain"></p>
<div class="films">
<div><strong id="real"></strong><div class="monitor"><video id="a" aria-label="Recuperación simulada" muted playsinline preload="auto"></video><svg id="zones0" viewBox="0 0 144 256" aria-hidden="true"></svg></div><span id="left"></span><span id="directA"></span></div>
<div><strong id="stop"></strong><div class="monitor"><video id="b" aria-label="Detención simulada" muted playsinline preload="auto"></video><svg id="zones1" viewBox="0 0 144 256" aria-hidden="true"></svg></div><span id="right"></span><span id="directB"></span></div>
</div>
<div class="flex" style="margin-top:12px"><span class="sub" id="track"></span><button id="overlay">Ver posición simulada</button></div>
<svg id="curve" preserveAspectRatio="none" role="img" aria-label="Diferencia RGB máxima entre los videos por fotograma"><path id="plotD" stroke="#298371" stroke-width="1"/><line id="t90" stroke="#b76622" stroke-width="2" stroke-dasharray="3 2" y1="0" y2="44"/><line id="mark" stroke="#102c39" stroke-width="1.2" y1="0" y2="44"/></svg>
<input aria-label="Avanzar los dos videos por fotograma" id="clock" type="range" min="0" step="1">
<div class="flex"><span id="delay"></span><span id="diff" class="sub"></span></div>
<p class="sub">En verde, la diferencia máxima de un canal RGB en toda la imagen. Cada par usa su propia escala. La línea naranja marca el T90 programado del primer video.</p>
<div class="buttons"><button id="prev" aria-label="Fotograma anterior">−1</button><button id="next" aria-label="Fotograma siguiente">+1</button><button id="first">Primera diferencia</button><button id="peak">Máxima diferencia</button></div>
<p class="sub" id="ab"></p>
<details><summary>¿Qué indican los círculos?</summary><p>Se agrupan 127 muestras del pulpejo en 13 zonas. Se muestra el centro de cada zona en la ventana de análisis más cercana, cada 0,25 s desde 0,5 hasta 9,75 s tras la retirada estimada. El botón alterna entre la posición estimada y la referencia del simulador sobre una cuadrícula de 144 × 256. Los videos muestran H.264. Debajo se indica el resultado de 328 al analizar cada formato por separado.</p></details>
</section>
<section>
<h2>¿Cuántas recuperaciones se midieron bien?</h2>
<p>Selecciona un grupo. La barra representa todas las recuperaciones programadas. Las falsas alarmas se cuentan aparte.</p>
{buttons}
<div class="legend"><span><i class="ok"></i>Error &lt;0,5 s</span><span><i class="miss"></i>Error ≥0,5 s</span><span><i class="empty"></i>Sin cifra válida</span></div>
{views}
<p class="sub">Una cifra es válida si se había producido el cruce al decidir. La cobertura divide las cifras válidas por todas las recuperaciones. Una misma mano puede aportar varios videos. Las copias son pruebas de perturbación sobre material previo.</p>
</section>
<section><h2>Una cámara simulada, cuatro archivos</h2>
<p>El lector 244 analizó por separado cuatro versiones de cada escena. Las cifras de las cuatro filas provienen de las mismas 96 recuperaciones y 96 controles.</p>
<div class="scroll"><table><thead><tr><th>Formato</th><th>Válidas</th><th>Aciertos</th><th>Error medio</th><th>Alarmas</th><th>Retraso¹</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="sub">¹ Pares cuya primera diferencia visible en cualquier píxel se retrasó más de 0,5 s respecto al primer fotograma del cruce. No es el error del T90. Se usó el mismo CRF numérico en los formatos con pérdida, con tasas de bits distintas.</p>
<p>Con RGB se consiguieron 11 aciertos nuevos y se perdió uno anterior. En las 22 recuperaciones medidas en ambos formatos, el error medio pasó de 0,202 a 0,209 s.</p></section>
<div class="grid">
<section><h2>Otra prueba cerca de 8 s</h2>
<p>Se añadieron 96 manos inéditas de 7,5 a menos de 8,5 s tras el examen. Con 244, los aciertos pasaron de {ta["hit"]} a {tb["hit"]} y las falsas alarmas de {ta["fp"]} a {tb["fp"]} al pasar de H.264 a RGB.</p>
<p>El error medio pasó de {number(ta["mae"],3)} a {number(tb["mae"],3)} s. Entre las 48 recuperaciones de al menos 8 s, se informó un tiempo inferior a 8 s en {ta["below8"]} de las {ta["from8"]} medidas con H.264 y en {tb["below8"]} de las {tb["from8"]} medidas con RGB.</p>
<p class="sub">Son errores de clasificación temporal en recuperaciones simuladas. Las falsas alarmas corresponden a cruces inexistentes al decidir.</p></section>
<section><h2>Directa 328 en el iPhone</h2><p>En Prueba de cámara · Laboratorio, centra la yema en los 13 puntos antes de pulsar Comparar captura directa. Se compara el cambio de rojo menos verde en cámara y en el MOV guardado.</p>
<p class="sub">La prueba sintética del Mac emparejó 1.200 de 1.200 cuadros. Falta medir en el teléfono. La cámara ya procesa el color antes de entregarlo a Capilar.</p></section>
</div>
{direct()}
<section><h2>Qué se midió</h2>
<p>Desde la retirada hasta recuperar el 90 % del cambio de color programado en el pulpejo. El lector dispone de 9,9 segundos desde el inicio estimado. Puede abstenerse. La cifra se considera falsa si aún no se produjo el cruce al decidir.</p>
<p>En 48.096 registros anteriores, 328 redujo las alarmas de 38 a 9 en total. Una apareció en una toma que 244 había rechazado. También hubo tres errores nuevos de al menos un segundo. Esos cambios impiden aprobarlo.</p></section>
<footer>2.304 tomas del examen · 384 adicionales · 48.096 registros de archivo<span>Sin validación clínica</span></footer>
</main><script id="bank" type="application/json">{chart}</script><script>{SCRIPT}</script></body></html>"""
    (HERE / "Capilar328.html").write_text(text + "\n")


if __name__ == "__main__":
    panel()

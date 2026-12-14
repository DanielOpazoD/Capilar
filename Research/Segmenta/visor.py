"""Informe local con la película simulada y las cuatro curvas. Sin conexión externa."""
import base64,csv,json,sys
from pathlib import Path
from real import read
base=Path('Research/Segmenta/final')
def charts(f):
 v=read(base/'ejemplo.csv')
 for r in v:
  for k in list(r):
   if k not in ['t_s','roi_x','roi_y','roi_ancho','roi_alto','recuperacion_pct','q1_pct','q2_pct','q3_pct','q4_pct']:del r[k]
   else:r[k]=float(r[k])if r[k] else None
 results=[read(p)[:5] for p in [base/'reserva215/reserva-resumen.csv',base/'historico-resumen.csv']]
 video=base64.b64encode((base/'ejemplo.mp4').read_bytes()).decode()
 html="""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Capilar 2.1.5 · Resultados</title>
<style>
:root{color-scheme:light;--ink:#102f3c;--mint:#007467;--muted:#45626b;--rule:#cbdedc}
*{box-sizing:border-box}body{margin:0 auto;padding:0 28px 42px;max-width:1080px;background:#f7faf9;color:var(--ink);font:16px/1.5 -apple-system,BlinkMacSystemFont,Arial,sans-serif;font-variant-numeric:tabular-nums}header{padding:26px 0 15px;border-bottom:1px solid var(--rule);display:flex;align-items:center;justify-content:space-between;color:var(--mint)}header span{font-size:13px;color:var(--muted)}h1{font-size:clamp(28px,4vw,46px);letter-spacing:-1.5px;line-height:1.12;margin:26px 0 12px}h2{font-size:24px;letter-spacing:-.6px;margin:22px 0 10px}p{margin:6px 0 16px;color:var(--muted);max-width:90ch}.metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin:24px 0 18px}.metrics div{border-top:3px solid var(--mint);padding-top:10px}.metrics div:last-child{border-color:#bc6326}.metrics strong{display:block;font-size:31px;line-height:1.3}.metrics span,small{color:var(--muted);font-size:14px}button{font:inherit;color:var(--ink);cursor:pointer;border:1px solid #b1cbc6;border-radius:8px;background:white;padding:7px 14px;margin:4px 2px}button[aria-pressed=true]{color:white;background:var(--ink);border-color:var(--ink)}button:hover{box-shadow:0 0 0 2px #99c8c1}button:focus-visible{outline:3px solid #db8a44}table{border-collapse:collapse;width:100%;min-width:640px;font-size:15px}th,td{padding:9px 10px;border-bottom:1px solid var(--rule);text-align:right}th{color:var(--muted);font-size:13px}td:first-child,th:first-child{text-align:left}td:nth-child(3){color:var(--mint);font-weight:650}tbody tr:first-child{background:#e2f1ee;font-weight:600}.overflow{overflow:auto;margin-bottom:8px}section{margin-top:20px;border-top:1px solid var(--rule);padding-top:4px}.example{display:grid;grid-template-columns:180px 1fr;gap:24px;background:#fff;padding:16px;border-radius:14px;border:1px solid var(--rule);align-items:center}.film{position:relative;max-width:180px;width:100%;margin:auto}video{display:block;width:100%;border-radius:9px;aspect-ratio:9/16}.film span{position:absolute;border:2px solid #03f3a0;box-shadow:0 0 0 1px #193934;border-radius:50%}.example svg{width:100%;max-height:190px}.example input{width:100%;accent-color:var(--mint)}.buttons{display:flex;gap:6px;flex-wrap:wrap}.buttons button{font-size:14px;padding:6px 11px}.note{background:#fcf1e5;color:#743e15;padding:14px 18px;margin-top:16px;border-left:3px solid #bc6326;font-size:15px}footer{margin-top:30px;padding-top:12px;border-top:1px solid var(--rule);font-size:14px;color:var(--muted)}@media(max-width:660px){body{padding:0 15px 28px}.metrics{gap:12px}.metrics strong{font-size:22px}.metrics span{font-size:13px}.example{grid-template-columns:1fr}.film{max-width:138px}header span{max-width:44%;text-align:right}}
</style>
<header><b>Capilar · 2.1.5</b><span>Investigación · 14 de diciembre de 2026</span></header>
<main><h1>Seis lecturas más en 720 maniobras</h1>
<p>En la serie nueva de simulaciones, cinco de esas seis lecturas cumplieron los criterios de tiempo y posición. El sexto tiempo quedó 0,513 s por debajo de la referencia. Las dos versiones fallaron en los mismos dos controles.</p>
<div class="metrics"><div><strong>49,4 %</strong><span>Cobertura anterior del 48,6 %</span></div><div><strong>344 / 720</strong><span>Lecturas completas, antes 339</span></div><div><strong>2 / 1.020</strong><span>Falsos positivos en ambas versiones</span></div></div>
<h2>Comparación por tipo de toma</h2>
<div class="buttons"><button id="a" aria-pressed="true">Serie nueva · 1.740</button><button id="b" aria-pressed="false">Serie histórica · 23.270</button></div>
<div class="overflow"><table><thead><tr><th>Escena</th><th>2.1.4</th><th>2.1.5</th><th>Ganadas</th><th>Completas</th><th>FP / controles</th></tr></thead><tbody id="rows"></tbody></table></div>
<small id="caption" aria-live="polite"></small>
<div class="note">El error absoluto medio de las lecturas aceptadas en la serie nueva fue de 0,157 s en ambas versiones. Doce de 356 tiempos se desviaron más de medio segundo. Los dos falsos positivos corresponden a una recuperación desigual entre lados, con guante azul o gris simulado.</div>
<section><h2>Qué se cuenta desde la retirada</h2>
<p>Ejemplo simulado con tres dedos y guante gris, de la serie histórica. La versión anterior lo rechazó. El contorno verde señala la muestra de color cuando queda visible. La curva gruesa reúne los cuatro cuadrantes.</p>
<div class="example"><div class="film"><video id="clip" muted playsinline preload="auto" src="data:video/mp4;base64,VIDEO"></video><span id="dot" hidden></span></div>
<div><b id="time"></b><svg id="chart" viewBox="0 0 610 163" role="img" aria-label="Curvas de recuperación por cuadrante y retorno conjunto al 90 por ciento"></svg>
<input type="range" id="slider" min="3" max="4.72" value="3.44" step=".01" aria-label="Posición en segundos del vídeo">
<div class="buttons"><button id="play">Reproducir</button><button id="t1">Retirada · 3,40 s</button><button id="t2">Despeje · 3,44 s</button><button id="t3">90 % · 4,217 s</button></div>
<small>Intervalo estimado de 0,817 s frente a 0,765 s programados. El tramo cubierto suma tiempo y carece de muestras de color.</small></div></div></section>
<section><h2>Localización en dos vídeos reales</h2>
<p>En 117 centros marcados a mano se pasó de 98 a 107 dentro del contorno. En I-MICRO se reconocieron 39 de 40 centros con guante y lámina de vidrio. En la prueba de Allen se reconocieron 68 de 77 centros, con varios dedos a la vista y sin guante. Estas maniobras permiten revisar la anatomía. El tiempo de presión digital directa sigue sin validarse en una serie de personas.</p>
<p>En las fotografías de prueba de 11K Hands, la máscara coincidió con el 91,1 % de la unión entre la región estimada y la etiqueta aproximada. Con oclusiones simuladas ese indicador se situó entre el 72,9 % y el 77,5 %.</p></section>
<footer>Evaluación técnica experimental. Los controles de vídeo y las fotos no acreditan precisión clínica ni superioridad frente a observadores humanos.</footer></main>
<script>
const dat=ROWS, points=POINTS, el=x=>document.getElementById(x), fmt=x=>Number(x).toLocaleString('es-CL');
function show(i){
 el('a').setAttribute('aria-pressed',String(i===0));el('b').setAttribute('aria-pressed',String(i===1));
 const name=['Total','Guante','Sin guante','Varios dedos','Guante y varios dedos'];
 el('rows').innerHTML=dat[i].map((r,j)=>'<tr>'+[name[j],fmt(r.cobertura_antes)+' / '+fmt(r.maniobras),fmt(r.cobertura_ahora)+' / '+fmt(r.maniobras),'+'+r.recuperadas,fmt(r.completos_ahora),r.fp_ahora+' / '+fmt(r.controles)].map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('');
 el('caption').textContent=(i?'Se recalcularon 2.058 rechazos elegibles y se conservaron las demás decisiones.':'Los dos motores procesaron las 524 escenas con sus variantes.')+' Los grupos se superponen. Completas y FP corresponden a 2.1.5.';
}
el('a').onclick=()=>show(0);el('b').onclick=()=>show(1);show(0);
const movie=el('clip'),slider=el('slider'),chart=el('chart'),dot=el('dot'),x=t=>38+552*(t-3)/1.72,y=q=>137-q*1.13;
let content='<rect x="38" width="'+(x(3.44)-38)+'" y="8" height="129" fill="#edf0ee"/>';
for(const q of [0,50,90])content+='<path d="M38 '+y(q)+'H590" stroke="#c8d9d7"/><text x="0" y="'+(y(q)+4)+'" fill="#4a666e" font-size="12">'+q+'%</text>';
for(const t of [3,3.4,3.8,4.2,4.6])content+='<text x="'+x(t)+'" y="158" text-anchor="middle" fill="#46636b" font-size="12">'+t.toFixed(1).replace('.',',')+' s</text>';
for(const key of ['q1_pct','q2_pct','q3_pct','q4_pct','recuperacion_pct']){
 const s=points.filter(r=>r.t_s>=3&&r.t_s<=4.72&&r[key]!=null).map(r=>x(r.t_s)+','+y(r[key])).join(' ');
 content+='<polyline points="'+s+'" fill="none" stroke="'+(key[0]=='q'?'#95b5d1':'#007766')+'" stroke-width="'+(key[0]=='q'?1.7:3.3)+'"/>';
}
chart.innerHTML=content+'<path d="M'+x(3.4)+' 6V137" stroke="#476879" stroke-dasharray="3 4"/><path id="cursor" d="M0 6V137" stroke="#ba5e23" stroke-width="2"/>';
function update(t){let p=points.reduce((a,b)=>Math.abs(b.t_s-t)<Math.abs(a.t_s-t)?b:a);slider.value=t;
 el('time').textContent=t.toFixed(3).replace('.',',')+' s  ·  '+(t<3.4?'Contacto':t<3.44?'Retirada, aún cubierto':t<4.21748?'Pulpejo visible':'Retorno al 90 %');
 el('cursor').setAttribute('transform','translate('+x(t)+' 0)');dot.hidden=t<3.44||!p.roi_ancho;
 if(!dot.hidden)Object.assign(dot.style,{left:100*p.roi_x+'%',top:100*p.roi_y+'%',width:100*p.roi_ancho+'%',height:100*p.roi_alto+'%'});
}
function move(t){movie.pause();movie.currentTime=t;update(t)}
slider.oninput=()=>move(+slider.value);el('t1').onclick=()=>move(3.4);el('t2').onclick=()=>move(3.44);el('t3').onclick=()=>move(4.21748);
el('play').onclick=()=>{if(movie.paused){if(movie.currentTime>=4.71||movie.currentTime<3)move(3);movie.playbackRate=.5;movie.play()}else movie.pause()};
function tick(){if(movie.paused)return;if(movie.currentTime>=4.72){move(4.72);return}update(movie.currentTime);requestAnimationFrame(tick)}
movie.onplay=()=>{el('play').textContent='Pausa';requestAnimationFrame(tick)};movie.onpause=()=>el('play').textContent='Reproducir';
if(movie.readyState>=1)move(3.44);else movie.onloadedmetadata=()=>move(3.44);update(3.44)
</script></html>"""
 Path(f).write_text(html.replace('VIDEO',video).replace('ROWS',json.dumps(results)).replace('POINTS',json.dumps(v)))
if __name__=='__main__':charts(sys.argv[1])

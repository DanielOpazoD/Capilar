"""Offline study viewer, aggregate synthetic data only."""

from pathlib import Path
import json

here = Path(__file__).resolve().parent


def get(name):
    return json.loads((here / (name + ".json")).read_text())


d = get("Resultados")
steps = get("Escalera")
page = """<!doctype html><html lang=es><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Capilar 78 · Dos pruebas de confianza</title><style>
*{box-sizing:border-box}body{background:#f4f6f7;color:#19344a;font:16px/1.5 system-ui;margin:0;font-variant-numeric:tabular-nums}main{max-width:990px;margin:auto;padding:24px}header,.flex{display:flex;justify-content:space-between;gap:10px;align-items:center;flex-wrap:wrap}header{padding:10px 0 20px;border-bottom:1px solid #cad9e0;color:#066658}h1{font-size:clamp(29px,5vw,46px);letter-spacing:-.05em;line-height:1.08;max-width:800px;margin-bottom:12px}h2{margin:0;line-height:1.18;letter-spacing:-.03em;font-size:23px}h3{font-size:16px;margin-bottom:4px}section{background:white;border:1px solid #dce4e8;border-radius:16px;margin:20px 0;padding:22px}small,footer{color:#456071}button,select{padding:9px;border:1px solid #bdcbd0;border-radius:8px;background:white;font:inherit;color:#213f53;font-weight:600;cursor:pointer;max-width:100%}button[aria-pressed=true]{background:#00695f;color:white}button{margin:2px}label{display:block;font-size:14px;color:#496474;margin-bottom:5px}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-size:15px}td,th{text-align:right;padding:12px 6px;border-bottom:1px solid #e0e7eb;white-space:nowrap}th:first-child,td:first-child{text-align:left}tr:last-child{font-weight:700;color:#00695f}p{margin:12px 0}.flag{background:#fcf0d8;color:#71460b;border-radius:10px;padding:14px}.metric{background:#e6f3f0;border-radius:12px;padding:14px}.tile{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:20px 0}.metric b{color:#03695e;font-size:clamp(21px,4vw,30px);display:block}.track{background:#eef2f4;height:14px;border-radius:4px;overflow:hidden;display:flex}.track span{background:#06766b}.track i{background:#e0a755}.rule{margin:12px 0}.lead{color:#00695f;font-size:13px;letter-spacing:.1em;text-transform:uppercase;font-weight:700;margin-bottom:8px}footer{font-size:14px}summary{cursor:pointer;font-weight:650}@media(max-width:650px){main{padding:12px}section{padding:14px}.tile{grid-template-columns:1fr}.metric{display:flex;justify-content:space-between;flex-wrap:wrap;align-items:center}.metric b{font-size:19px}.metric small{width:100%}td,th{font-size:13px}button{font-size:14px}}
</style><main><header><b>◒ &nbsp; Capilar 78</b><small>Investigación · Simulación</small></header>
<h1>¿Cuándo podemos dar una cifra?</h1>
<p>Un acierto exige que el error sea menor de 0,50 segundos. El reloj parte al comenzar la retirada y se detiene al recuperar el 90 % de la señal del pulpejo.</p>
<section><div class=lead>01 · Video completo</div><h2>200 manos y 400 recuperaciones</h2>
<p>Se probaron 1.200 videos sintéticos y 1.040 variantes de iluminación. Elige qué parte de la cadena quieres revisar.</p>
<div id=stage><button data-s=total>Todos</button><button data-s=previo>Con perfil previo</button><button data-s=recuperado>Antes descartados</button><button data-s=ausente>Sin señal</button></div>
<div id=table aria-live=polite></div><p class=flag id=note></p>
<p>En la prueba completa, el único acierto adicional tuvo un error de 0,439 s. El error medio pasó de 0,3937 a 0,3947 s. Se mantiene la versión de referencia.</p><h3>Duración de los rellenos en la prueba completa</h3><small>Verde · aciertos &nbsp; Ámbar · error ≥ 0,50 s &nbsp; Gris · sin cifra válida</small><div id=bars></div>
<details><summary>¿Qué entra en cada denominador?</summary><p>La cobertura usa todos los cruces, incluidas las abstenciones. El error absoluto medio solo incluye cifras válidas. Un falso es una emisión sin cruce o anterior al cruce. Los controles incluyen variantes de una misma mano. La franja de duración siempre muestra a las 200 manos con el lector 78.</p></details>
<h3>¿Qué pasó en los 200 rellenos de 6 s o más?</h3>
<p>El lector previo ya medía 10. En la ruta nueva faltó señal o calidad en 4 casos. En 139, las redes dieron una señal débil o discreparon sobre el tiempo. Los otros 47 quedaron por debajo del umbral de seguridad.</p></section>
<section><div class=lead>02 · Señal simulada</div><h2>¿Reconoce el mismo comienzo con finales distintos?</h2>
<p>3.000 familias de señales, cada una con una recuperación y tres controles. Las redes reciben los mismos datos al inicio de la recuperación y de su detención. Elige cuánto tiempo pueden observar.</p>
<div class=flex><div id=time><button data-t="3.0">3 s</button><button data-t="5.0">5 s</button><button data-t="7.0">7 s</button><button data-t="9.75">9,75 s</button></div>
<select id=arm aria-label="Entrenamiento"><option value=luz>Máscara y luz</option><option value=mascara>Solo máscara</option><option value=completa>Secuencia completa</option></select></div>
<div id=stress aria-live=polite></div>
<p class=flag>Estas son salidas internas de las redes. No son mediciones emitidas por la aplicación. La prueba de señales omite el video, la orientación y la detección de retirada.</p></section>
<section><div class=lead>03 · Una toma humana</div><h2>La exposición cambia lo que se puede medir</h2><p>En el ejemplo real, el pulgar ya cubría el dedo al comenzar y solo quedaban unos 1,8 s de grabación tras retirarlo. El canal rojo estaba próximo al máximo digital en buena parte del pulpejo. El lector se abstuvo.</p><p>En la prueba histórica de recorte de rojo, 135 de 470 tiempos internos se desplazaron al menos medio segundo. Una reconstrucción experimental bajó esa cantidad a 97, pero aumentó la confianza en muchos controles. Se dejó fuera del lector.</p></section>
<footer>Datos locales · Sin imágenes personales · No validado clínicamente</footer></main>
<script>
const D=REPLACE_DATA,S=REPLACE_STEPS,$=s=>document.getElementById(s),num=(n,k=1)=>n==null?'—':n.toLocaleString('es-CL',{minimumFractionDigits:k,maximumFractionDigits:k}),pct=n=>n==null?'—':num(n*100,2)+' %';
function video(s){document.querySelectorAll('[data-s]').forEach(b=>b.setAttribute('aria-pressed',s===b.dataset.s));let a=s==='total'?D:D.stage[s]; if(!a){$('table').textContent='Sin registros';return}
let html='<p>'+a['78'].crossings+' cruces y '+a['78'].controls+' controles.</p><div class=scroll><table><tr><th>Versión</th><th>Cifras</th><th>Cobertura</th><th>Aciertos</th><th>Error medio</th><th>Falsos</th></tr>';
for(let k of ['76','77C','78']){let r=a[k];html+='<tr><td>'+k+'</td><td>'+r.valid+'</td><td>'+pct(r.coverage)+'</td><td>'+r.hit+'</td><td>'+(r.mae==null?'—':num(r.mae,3)+' s')+'</td><td>'+r.fp+'</td></tr>'}
$('table').innerHTML=html+'</table></div>';$('note').textContent='Frente a 77C · cifras válidas +'+a.added+' · aciertos +'+a.gain+' · falsos nuevos '+a.newFP+'.'}
document.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>video(b.dataset.s));video('total');
['Menos de 3 s','3 a menos de 6 s','6 a menos de 8 s','8 a 9,5 s'].forEach((label,i)=>{let a=D.duration[[0,3,6,8][i]]['78'];$('bars').innerHTML+='<div class=rule><div class=flex><b>'+label+'</b><small>'+a.hit+(a.hit===1?' acierto · ':' aciertos · ')+a.valid+' cifras · '+a.crossings+' cruces</small></div><div class=track><span style="width:'+100*a.hit/a.crossings+'%"></span><i style="width:'+100*(a.valid-a.hit)/a.crossings+'%"></i></div></div>'});
let time='9.75';function plot(t){time=t;document.querySelectorAll('[data-t]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.t===t));let v=S[t],r=v[$('arm').value],d=r.diagnostic90;
$('stress').innerHTML='<div class=tile>'+[['Indistinguibles',v.identical+' / 3.000','Mismo prefijo óptico'],['Cruces ocurridos',r.oracle.n+' / 3.000','Según el simulador'],['Brier',num(r.brier,3),'Más bajo es mejor']].map(([a,b,c])=>'<div class=metric>'+a+'<b>'+b+'</b><small>'+c+'</small></div>').join('')+'</div><p>Con la señal disponible hasta ese momento, la probabilidad interna de cruce llegó al 90 % en '+d.true+' recuperaciones ya ocurridas y se anticipó en '+d.early+'.</p><h3>Controles que alcanzaron esa probabilidad</h3>'+['Detención','Detención con luz','Recuperación activa'].map((a,i)=>'<div class=flex><span>'+a+'</span><b>'+d.falseByArm[i]+' / 3.000</b></div>').join('')}
document.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>plot(b.dataset.t));$('arm').onchange=()=>plot(time);plot(time);
</script></html>"""
(here / "Panel.html").write_text(
    page.replace("REPLACE_DATA", json.dumps(d)).replace(
        "REPLACE_STEPS", json.dumps(steps)
    )
)

"""Comparador sin dependencias ni llamadas de red."""

from rutas544 import HERE
import json


def main():
    data = json.loads((HERE / "Resultados544.json").read_text())
    panel = """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Capilar 544 · Identidad y tiempo</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6f4;color:#163842;font:16px/1.5 system-ui}main{max-width:1060px;padding:24px 20px 40px;margin:auto}
header,nav,.line{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}header{font-weight:700;border-bottom:1px solid #c2d2cb;padding-bottom:18px}
header small{color:#516b70}h1{font-size:clamp(28px,4vw,44px);letter-spacing:-.045em;line-height:1.1;margin:28px 0 12px}
p{max-width:78ch;margin:12px 0}nav{justify-content:flex-start;margin:22px 0}button{font:inherit;border:1px solid #adc2bf;border-radius:9px;padding:9px 15px;background:white;color:inherit;cursor:pointer}
button[aria-pressed=true]{background:#00685e;color:white;border-color:#00685e}section{background:white;border:1px solid #d9e3df;border-radius:16px;padding:22px;margin-bottom:16px}
h2{margin:0 0 14px;font-size:21px;letter-spacing:-.025em}.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.track{height:14px;background:#ecf1ef;border-radius:4px;margin:6px 0 16px;overflow:hidden}.track i{display:block;background:#68869a;height:100%}.track i.b{background:#008877}
strong{font-size:20px}small,.note{color:#4d6972}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:10px 5px;border-bottom:1px solid #e0e8e5}td:first-child,th:first-child{text-align:left}td:nth-child(3){font-weight:650}.alert{color:#aa4019;font-weight:700}
@media(max-width:690px){.grid{display:block}main{padding:16px 12px}section{padding:15px}button{padding:7px 10px}table{font-size:14px}strong{font-size:18px}}
</style><main><header><span>Capilar 540–544</span><small>Simulación · Investigación · 96 manos</small></header>
<h1>¿Midió el mismo pulpejo?</h1><p>Elige cuánto video queda tras el inicio de la retirada. Un acierto exige seguir la zona comprimida y medir el T90 con menos de medio segundo de error.</p>
<nav id="tabs" aria-label="Tiempo posterior a la retirada"></nav><div aria-live="polite" id="view"></div>
<section><h2>Cómo interpretar la comparación</h2>
<p>Las barras muestran proporciones dentro de dos grupos diferentes. La primera incluye las 864 tomas. La segunda solo incluye las tomas que alcanzaron el 90 % dentro de la ventana elegida.</p>
<p>Las nueve versiones por mano combinan tres curvas con tres codificaciones. El intervalo se obtiene remuestreando manos completas. Los cinco cortes usan las mismas tomas.</p>
<p class="note">Un control detenido al 89 o 89,5 % o sin blanqueamiento nunca debería producir una cifra. Una cifra anticipada aparece cuando el cruce ocurrirá después del corte. La abstención no equivale a un relleno prolongado.</p></section>
<footer>Prototipo experimental · Sin validación clínica · Sin imágenes personales</footer></main><script>
const d=DATA, fmt=(n,digits=1)=>n.toFixed(digits).replace('.',','), pct=(n,total)=>fmt(100*n/total)+' %';
function openCut(k){
for (let e of document.querySelectorAll('button'))e.setAttribute('aria-pressed',e.value===k);
let r=d[k],a=r.old,b=r.new;
function chart(title,id,total){
return '<section><h2>'+title+'</h2>'+[a,b].map((m,i)=>'<div class="line"><span>'+(i?'544':'538R')+'</span><strong>'+m[id]+' / '+total+' · '+pct(m[id],total)+'</strong></div><div class="track"><i class="'+(i?'b':'')+'" style="width:'+100*m[id]/total+'%"></i></div>').join('')+'</section>'}
const row=(title,prop,n='')=>'<tr><td>'+title+'</td>'+[a,b].map(m=>'<td>'+(prop==='mae'?(m.mae==null?'—':fmt(m.mae,3)+' s'):m[prop]+n)+'</td>').join('')+'</tr>';
document.querySelector('#view').innerHTML='<div class="grid">'+chart('Tejido seguido correctamente','target',b.n)+chart('Tejido y tiempo correctos','joint',b.visible)+'</div><section><h2>Resultados del mismo grupo</h2><table><tr><th>Medida</th><th>538R</th><th>544</th></tr>'+row('Cifras con T90 visible','reported',' / '+b.visible)+row('Manos con acierto conjunto','jointHands')+row('Error medio en cifras con cruce','mae')+row('Cifras sin identidad confirmada','wrong')+row('Falsos positivos','fp',' / '+b.controls)+row('Cifras anticipadas','premature',' / '+b.truncated)+'</table><p>Diferencia de aciertos conjuntos de <b>'+r.paired.delta+'</b> tomas. Intervalo del 95 % entre '+fmt(r.paired.ci[0],0)+' y '+fmt(r.paired.ci[1],0)+'.</p><p class="'+(r.newFP?'alert':'note')+'">'+r.newFP+' cifras nuevas en controles o antes del cruce.</p></section><section><h2>Pruebas ópticas adicionales de 544</h2><p>Con tejido congelado y cambio global de luz se emitieron <b>'+r.exposure+' de 96</b> cifras. Con brillo local sobre una recuperación detenida se emitieron <b>'+r.localLight+' de 96</b>.</p></section>';
}
for(let k of ['corto','1','2','3','5']){let e=document.createElement('button');e.value=k;e.textContent=k==='corto'?'1,7–2,2 s':k+' s';e.onclick=()=>openCut(k);document.querySelector('#tabs').append(e)}
openCut('corto')</script></html>"""
    (HERE / "Capilar544.html").write_text(
        panel.replace("=DATA,", "=" + json.dumps(data, ensure_ascii=False) + ",")
    )


if __name__ == "__main__":
    main()

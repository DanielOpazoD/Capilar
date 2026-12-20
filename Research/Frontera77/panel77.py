"""Standalone dashboard, with no network access."""

from pathlib import Path
import json

here = Path(__file__).resolve().parent


def load(name):
    return json.loads((here / (name + ".json")).read_text())


report = load("Resultados")
data = {k: report[k] for k in ["total", "ciega77", "replica77"]}
html = """<!doctype html><html lang=es><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Capilar 77 · Pruebas independientes</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f1f5f6;color:#153049;font:16px/1.5 system-ui;font-variant-numeric:tabular-nums}main{max-width:1050px;margin:auto;padding:22px}header,nav,.row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}header{border-bottom:1px solid #cfdbdf;padding:10px 0 16px;color:#006b60}h1{font-size:clamp(28px,5vw,44px);line-height:1.09;letter-spacing:-.04em;margin-bottom:10px}h2{font-size:21px;line-height:1.15;letter-spacing:-.025em;margin:0 0 15px}p{margin:10px 0}small,footer{color:#496372}section{background:white;margin:17px 0;border:1px solid #dce5e8;border-radius:14px;padding:22px}button,select{cursor:pointer;background:white;color:inherit;border:1px solid #c5d4dc;font:inherit;font-weight:600;border-radius:9px;padding:10px}button[aria-pressed=true]{background:#00675e;color:white}nav{margin-top:25px}nav div{display:flex;gap:5px;flex-wrap:wrap}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:18px 0}.card{background:#e1f1ed;border-radius:10px;padding:12px;overflow-wrap:anywhere}.card b{display:block;font-size:clamp(20px,3vw,30px);color:#00665b}.chart{margin:22px 0}.track{background:#e6edf0;height:15px;border-radius:3px;display:flex;overflow:hidden;width:100%}.good{background:#00796b}.bad{background:#d48b36}.key i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px}.key{font-size:14px;margin-right:12px}table{border-collapse:collapse;width:100%;font-size:15px}th,td{text-align:right;padding:12px 8px;border-bottom:1px solid #e0e8ec}th:first-child,td:first-child{text-align:left}th{color:#496372}tr:last-child{color:#00675e;font-weight:700}.scroll{overflow:auto}.notice{background:#fff2db;border-radius:8px;padding:13px;color:#714716}a{color:#00675e}footer{font-size:14px;margin-bottom:32px}@media(max-width:710px){main{padding:12px}section{padding:15px}.cards{grid-template-columns:1fr 1fr}.card{padding:9px}button{font-size:14px;padding:8px}td,th{font-size:13px;padding:8px 6px}}
</style><main><header><b>◒ &nbsp; Capilar 77</b><small>Laboratorio · Video simulado</small></header>
<h1>¿Cuántos rellenos medimos bien?</h1>
<p>Contamos desde que el operador comienza a retirar el dedo hasta que el pulpejo recupera el 90 % del color simulado. Un acierto exige menos de medio segundo de error absoluto.</p>
<nav><div><button data-k=total>Ambas pruebas</button><button data-k=ciega77>160 manos</button><button data-k=replica77>200 manos</button></div><select aria-label="Método" id=method><option value="77">Capilar 77</option><option value="76">Capilar 76</option><option value="SoloTiempo">Solo cambiar el tiempo</option><option value="SoloAdmision">Solo admitir más casos</option><option value="Local">Corrección local</option></select></nav>
<div aria-live=polite id=display></div>
<section><h2>Cómo leer la comparación</h2><p>Las barras incluyen todos los cruces. Cada mano aporta dos recuperaciones, cuatro controles originales y variantes de iluminación. Los controles sirven para estudiar falsos positivos y se cuentan aparte de los cruces.</p><p>El error medio solo se calcula entre cifras válidas. La corrección local usa los perfiles anteriores y las señales ópticas. Las dos pruebas parciales separan el permiso de emitir de la estimación temporal. Las filas pueden coincidir cuando la regla conserva la decisión anterior.</p>
<p>El intervalo refleja 10.000 remuestreos por mano. Si incluye cero, los resultados son compatibles con ausencia de cambio. Ninguna de estas pruebas determina el rendimiento en pacientes.</p></section>
<footer>Investigación retrospectiva · Cierre a 9,90 s · Sin uso clínico · Datos incorporados al archivo</footer></main>
<script>
const data=DATASET, fmt=(v,n=1)=>v==null?'—':v.toLocaleString('es-CL',{minimumFractionDigits:n,maximumFractionDigits:n}),pct=v=>v==null?'—':fmt(v*100)+' %',sec=v=>v==null?'—':fmt(v,3)+' s';
let key='total';const sel=document.getElementById('method');
function paint(){
 document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===key));
 const d=data[key],k=sel.value,r=d[k],ci=d.ci;
 let h='<div class=cards>'+[['Aciertos globales',r.hit+' / '+r.crossings,pct(r.yield_hits)+' de los cruces'],['Cobertura',pct(r.coverage),r.valid+' cifras válidas'],['Error medio',sec(r.mae),pct(r.precision)+' en margen'],['Falsos positivos',r.fp,r.newFP+' nuevos frente a 76']].map(([a,b,c])=>'<div class=card><small>'+a+'</small><b>'+b+'</b><small>'+c+'</small></div>').join('')+'</div>';
 h+='<section><h2>Resultado según la duración real</h2><span class=key><i class=good></i>Acierto</span><span class=key><i class=bad></i>Error ≥ 0,5 s</span><span class=key><i style="background:#e6edf0"></i>Sin cifra válida</span>';
 ['Menos de 3 s','3 a menos de 6 s','6 a menos de 8 s','8 a 9,5 s'].forEach((a,i)=>{let z=d.duration[i][k];h+='<div class=chart><div class=row><b>'+a+'</b><small>'+z.hit+' aciertos · '+z.valid+' cifras · '+z.crossings+' cruces</small></div><div class=track><div class=good style="width:'+100*z.hit/z.crossings+'%"></div><div class=bad style="width:'+100*(z.valid-z.hit)/z.crossings+'%"></div></div></div>'});
 h+='<p class=notice>'+d.noProfile+' de '+r.crossings+' recuperaciones quedaron sin perfil antes de la nueva red. Hubo '+r.false_control+' falsas emisiones entre '+r.controls+' controles y '+r.early+' emisiones anticipadas.</p></section>';
 h+='<section><h2>Comparación emparejada</h2><div class=scroll><table><tr><th>Configuración</th><th>Cifras</th><th>Aciertos</th><th>Error medio</th><th>Falsos</th></tr>';
 for(let [a,b] of [['76','Capilar 76'],['Local','Corrección local'],['SoloTiempo','Solo tiempo'],['SoloAdmision','Solo admisión'],['77','Capilar 77']]){let z=d[a];h+='<tr><td>'+b+'</td><td>'+z.valid+'</td><td>'+z.hit+'</td><td>'+sec(z.mae)+'</td><td>'+z.fp+'</td></tr>'}
 h+='</table></div><p>Capilar 77 ganó '+d['77'].gain+' aciertos y perdió '+d['77'].lost+' frente a 76. El intervalo del 95 % para el cambio del error medio va de '+sec(ci.mae[0])+' a '+sec(ci.mae[1])+'.</p></section>';
 document.getElementById('display').innerHTML=h;
}
sel.onchange=paint;document.querySelectorAll('button').forEach(b=>b.onclick=()=>{key=b.dataset.k;paint()});paint()
</script></html>"""
(here / "Panel.html").write_text(
    html.replace("DATASET", json.dumps(data, ensure_ascii=False))
)

"""Hoja de resultados autocontenida. Solo datos agregados."""

import json

from banco596 import HERE

TEMPLATE = """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Capilar 600 · Comparación de modelos</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f6f5;font:16px/1.5 system-ui;color:#173345}
main{max-width:1060px;padding:26px 24px;margin:auto}header,.line,.choice{display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap}
header{font-weight:700;color:#056a61;border-bottom:1px solid #c5d4d4;padding-bottom:12px}
small,footer{color:#48636b;font-size:14px}h1{font-size:clamp(26px,4vw,38px);letter-spacing:-.04em;line-height:1.1;margin:30px 0 12px}
h2{font-size:20px;margin:0 0 14px}p{margin:9px 0 15px}select,button{border:1px solid #a7bfbe;background:white;border-radius:9px;color:inherit;padding:.65rem .8rem;font:inherit;max-width:100%}
label{display:grid;gap:4px;font-weight:600}button{cursor:pointer}button[aria-pressed=true]{background:#036b61;color:white}
section{padding:20px 22px;border-radius:15px;background:white;border:1px solid #dbe5e3;margin:17px 0}
.row{margin:14px 0}.track{height:12px;background:#edf1f2;border-radius:4px;margin-top:4px}.track>div{border-radius:4px;height:100%;background:#708896}
.t600 .track>div{background:#06766b}.t588b .track>div{background:#45639a}b{font-variant-numeric:tabular-nums}
.wrap{overflow:auto}table{width:100%;font-size:15px;border-collapse:collapse;white-space:nowrap}
th,td{padding:9px 10px;text-align:right;border-bottom:1px solid #e5ebec;font-variant-numeric:tabular-nums}
th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:white}tr.t600 td{background:#e8f4f1;color:#035f57;font-weight:650}
.note{border-left:4px solid #14756d;padding:10px 14px;background:#f0f7f5;margin:20px 0 6px}
#desc{max-width:850px}#note{font-size:15px}footer{padding:4px 0 30px}
@media(max-width:600px){main{padding:16px 12px}section{padding:14px 12px}label{width:100%}select{width:100%}body{font-size:15px}th,td{padding:8px 7px}}
</style>
<main><header>Capilar &nbsp; / &nbsp; 596–600 <small>Simulación · Investigación</small></header>
<h1>¿Qué aprendió Capilar del profesor?</h1>
<p id="desc">El alumno 600 lee señales pasivas compatibles con la captura del iPhone. El profesor 588B recibe además dos iluminadores simulados. El comienzo de la retirada está anotado en todos los ensayos.</p>
<div class="choice"><label>Prueba<select id="bank"></select></label><label>Duración del T90<select id="range"><option value="llegadas">Todas las recuperaciones</option><option value="rapidas">Menos de 3 s</option><option value="medias">De 3 a menos de 6 s</option><option value="lentas">De 6 a 8 s</option><option value="limite">De 7,5 a 8 s</option></select></label></div>
<section><h2>Aciertos con error menor de 0,5 s</h2><div id="bars"></div>
<small>Dividimos por todas las recuperaciones del tramo, incluidas las que quedaron sin cifra.</small>
<div class="note" id="note"></div></section>
<section><h2>Precisión y falsas alarmas</h2><div id="table" class="wrap"></div>
<p><small>600 estricto aplica un corte de 0,80 en lugar de 0,44. 600R exige además concordancia espacial y cromática sobre la regla de 0,44. El error medio absoluto solo incluye las recuperaciones con cifra. Los controles y las anticipaciones se cuentan sobre el banco completo, aunque cambies el tramo. Una anticipación asigna un T90 de hasta 8 s a un cruce posterior.</small></p>
<div id="alerts"></div></section>
<section id="fx"><h2>¿Cuánto aportó enseñar con 588B?</h2>
<div id="factor" class="wrap"></div><p id="delta"></p><small>Las cuatro variantes parten de 594 y usan un criterio común. El efecto promedio de enseñar combina B menos A y D menos C. El intervalo del 95 % se obtiene remuestreando familias, no cuadros de una misma toma. Todos los tiempos entran en este análisis.</small></section>
<footer>Datos sintéticos. Sin validación clínica. Los resultados no permiten atribuirle esta precisión al iPhone en pacientes. La lectura requiere reposo previo, la retirada anotada y 10 s de observación. El silencio no indica que el relleno esté prolongado.</footer></main>
<script>
const db=INSERT_DATA, banks={pareados:"Cuatro bancos emparejados",optico:"Óptica",camara:"Cámara",dificil:"Iluminación difícil",replica:"Réplica",swift:"Cuadros Swift · 1080p",externo:"Otro simulador con copias",historico:"Histórico de siete bancos",anillo:"Periferia sincronizada",testigo:"Periferia independiente",segunda:"Confirmación · 960 familias",confirmacion:"Confirmación · Swift 1080p",alterna:"Confirmación · Otro simulador"};
const $=id=>document.getElementById(id), fmt=(v,d=1)=>v==null?'—':v.toLocaleString('es-CL',{minimumFractionDigits:d,maximumFractionDigits:d}), name=k=>k==="estricto"?"600 estricto":k.slice(1).toUpperCase(), pct=r=>r.n?100*r.aciertos/r.n:0;
const tbl=(h,arr)=>'<table><thead><tr>'+h.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+arr.map(row=>'<tr class="t'+row[0].toLowerCase()+'">'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
function render(){
let key=$('bank').value,g=$('range').value,d=db[key],m=d.modelos,keys=['c582','c594','c600','estricto','c600R','c588b'].filter(k=>m[k]),v=m.c600;
$('bars').innerHTML=keys.map(k=>{let a=m[k][g];return '<div class="row t'+k.slice(1)+'"><div class="line"><b>'+name(k)+'</b><span>'+a.aciertos+' de '+a.n+' · <b>'+(a.n?fmt(pct(a))+' %':'—')+'</b></span></div><div class="track"><div style="width:'+pct(a)+'%"></div></div></div>'}).join('');
$('note').textContent=({segunda:'La segunda lectura 600R añade un filtro cromático. Se evaluó tras cerrar el estudio principal, en nuevas familias.',confirmacion:'32 nuevos perfiles procesados por el extractor Swift. Se conservaron las 13 pérdidas técnicas en el denominador.',alterna:'Nuevas curvas con una copia indistinguible por cada recuperación. La información de cámara es insuficiente en esos pares.',swift:'Son cuadros generados y procesados por el código Swift en el Mac. En 37 de 588 tomas faltó señal. Las pérdidas se incluyen en el total.',externo:'Cada llegada tiene un control con los mismos datos pasivos. Una decisión idéntica es inevitable.',historico:'Las 15.992 filas incluyen varias explicaciones causales para una misma señal pasiva. Estos bancos ya se usaron en comparaciones previas.',anillo:'Tres testigos se contaminan con la curva de su familia.',testigo:'Solo cambia la curva de tres testigos. Procede de otra familia.'})[key]||'La comparación es por escena. El profesor dispone de más información óptica que el alumno. Los cuatro bancos suman 2.560 familias.';
$('table').innerHTML=tbl(['Modelo','Cifras','Error (s)','FP / controles','Anticipaciones','Balance U(2)'],keys.map(k=>{let t=m[k],a=t[g];return [name(k),a.cifras+'/'+a.n,fmt(a.mae,3),t.fp+'/'+t.controles,t.anticipa+'/'+t.pendientes,fmt(t.u2)]}));
$('alerts').textContent='Frente a 594 en todo el banco, 600 aporta '+v.gana+' aciertos y pierde '+v.pierde+'. Añade '+v.nuevos+' falsos positivos y evita '+v.evitados+'. El balance U(2) resta las cifras erróneas y penaliza el doble las tasas de falsas alarmas y anticipaciones.';
$('fx').hidden=!d.efectos;if(!d.efectos)return; $('factor').innerHTML=tbl(['Variante','Aciertos','FP','Anticipaciones','U(2)'],['A','B','C','D'].map((k,i)=>{let t=m[k];return [k+' · '+['Continuación','Profesor','Espacio','Ambos'][i],t.llegadas.aciertos+'/'+t.llegadas.n,t.fp,t.anticipa,fmt(t.u2)]}));
let a=d.efectos.profesor.aciertosPP,b=d.efectos.profesor.fpPP;
$('delta').textContent='Efecto de enseñar sobre los aciertos de todas las duraciones, '+fmt(a[0],2)+' puntos porcentuales (intervalo de '+fmt(a[1],2)+' a '+fmt(a[2],2)+'). En la tasa de falsos positivos, '+fmt(b[0],2)+' puntos.';
}
Object.entries(banks).forEach(([k,v])=>$('bank').add(new Option(v,k)));$('bank').onchange=$('range').onchange=render;render()
</script></html>"""
if __name__ == "__main__":
    doc = json.loads((HERE / "Resultados600.json").read_text())["bancos"]
    extra = json.loads((HERE / "Confirmacion600.json").read_text())
    doc.update({k: extra[k] for k in ("segunda", "alterna", "confirmacion")})
    (HERE / "Capilar600.html").write_text(
        TEMPLATE.replace(
            "INSERT_DATA",
            json.dumps(
                {k: v for k, v in doc.items() if not k.startswith("h_")},
                ensure_ascii=False,
                separators=(",", ":"),
            ),
        )
    )

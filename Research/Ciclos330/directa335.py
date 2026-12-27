"""Inspección local de resúmenes Directa 334, sin persistencia ni red."""

import json
from pathlib import Path


def direct():
    sample = json.loads(Path(__file__).with_name("Directa334.json").read_text())
    assert sample["pairs"] == 1200 and sample["schema"] == "capilar-direct-328"
    return PAGE.replace(
        "__SAMPLE__", json.dumps(sample, separators=(",", ":"), allow_nan=False)
    )


PAGE = """
<section id="camera">
<h2>Explora las 13 zonas de una toma</h2>
<p>Elige el resumen JSON de Directa 334 guardado en el teléfono o explora la prueba del Mac. El archivo se procesa en esta página. No se guarda ni se transmite.</p>
<div class="buttons"><input id="phonefile" type="file" accept=".json,application/json"><label for="phonefile">Abrir resumen del iPhone</label><button id="reset">Volver al ejemplo</button></div>
<p role="status" id="source"></p>
<div class="flex"><strong>Error absoluto medio del cambio de R−G</strong><select id="period" aria-label="Duración de cada ventana"><option value="long">1 segundo</option><option value="short">250 milisegundos</option></select></div>
<div class="grid">
<div><div id="map" aria-label="Zonas del pulpejo"></div>
<small>Elige una zona. La 7 está en el centro. Mayor intensidad de color indica mayor diferencia dentro de la toma. Los números están en niveles de color.</small></div>
<div id="stats" aria-live="polite"></div>
</div>
<p class="sub">Se comparan ventanas superpuestas de cámara y MOV, incluidas las de otros momentos de la maniobra. El error normalizado usa el cambio de 100 × (R−G)/(R+G), en puntos porcentuales. El ajuste mide la distancia a la posición común. Solo cuentan los tramos utilizables. Este mapa no mide perfusión, posición de la presión ni T90.</p>
</section>
<style>
#camera .buttons label{margin:0;background:#0b655c;color:white;padding:8px 12px}
#map{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;margin:19px auto;max-width:365px}
#map button{color:#123e39;min-width:0;padding:6px 1px;border:1px solid #95bbb4;font-size:13px;font-variant-numeric:tabular-nums}
#map b{font-size:11px;display:block;margin-bottom:3px}
#map button[aria-pressed=true]{outline:3px solid #075f56;outline-offset:1px}
#stats table{font-size:14px}#stats td:last-child{white-space:nowrap}
</style>
<script>
(()=>{
const by=id=>document.getElementById(id), demo=__SAMPLE__;
let data=demo, chosen=7, epoch=0;
const level=n=>n==null?'—':n.toFixed(3).replace('.',',');
const counts=['comparable','informative','attenuated','inverted','erased','weak','weakInverted','weakErased'];
const check=ok=>{if(!ok)throw Error()};
function valid(s){
 check(s.trackingVersion===334);
 check(s.schema==='capilar-direct-328' && Array.isArray(s.zones) && s.zones.length===13);
 const num=n=>Number.isSafeInteger(n)&&n>=0&&n<=1e7;
 for(const k of ['pairs','lost','dropped','skipped','unstable','gaps','maximumOffsetUS']) check(num(s[k]));
 check(s.pairs>0&&s.pairs<=1200&&s.maximumOffsetUS<=4000&&s.lost<=s.pairs&&s.unstable<=s.pairs&&s.gaps<s.pairs);
 s.zones.forEach((z,i)=>check(z.number===i+1 && num(z.valid)&&num(z.clipped)&&z.valid+z.clipped<=s.pairs));
 for(const z of s.zones){
   const m=z.local;
   check(['tested','tracked','corrected','weakTexture','ambiguous','mismatch','edge'].every(k=>num(m[k])));
   check(m.tested<=s.pairs && m.tracked<=m.tested && m.corrected<=m.tracked);
   check(m.tracked ? Number.isFinite(m.meanResidualPixels)&&m.meanResidualPixels>=0 : m.meanResidualPixels==null);
 }
 for(const k of ['long','short']){
  for(const x of [s,...s.zones]){
   const v=x[k];
   check(counts.every(key=>num(v[key]))&&v.informative+v.weak<=v.comparable);
   check(v.comparable<=(x===s?s.pairs*13:x.valid));
   check(v.attenuated<=v.informative&&v.inverted<=v.attenuated&&v.erased<=v.attenuated&&v.weakInverted<=v.weak&&v.weakErased<=v.weak);
   const e=v.meanAbsoluteError,c=v.meanAbsoluteChromaError;
   check(v.comparable ? Number.isFinite(c)&&c>=0&&c<=400 : c==null);
   check(v.comparable ? Number.isFinite(e)&&e>=0&&e<=1020 : e==null);
  }
  for(const key of counts)check(s.zones.reduce((v,z)=>v+z[k][key],0)===s[k][key]);
 }
 return s;
}
function update(){
 const map=by('map'),period=by('period').value;
 map.replaceChildren();
 const max=Math.max(.001,...data.zones.map(z=>z[period].meanAbsoluteError||0));
 const cells=[3,7,8,9,11,12,13,14,15,17,18,19,23];
 data.zones.forEach((z,i)=>{
  const cell=cells[i]-1, el=document.createElement('button'), value=z[period].meanAbsoluteError;
  el.style.gridColumn=1+cell%5; el.style.gridRow=1+Math.floor(cell/5);
  el.style.background=value==null?'#f4f4f4':'rgba(47,175,152,'+(.05+.50*value/max)+')';
  el.setAttribute('aria-pressed',z.number===chosen);
  el.setAttribute('aria-label','Zona '+z.number+', error '+level(value));
  const badge=document.createElement('b');badge.textContent=z.number;
  el.append(badge,level(value));el.onclick=()=>{chosen=z.number;update();map.children[i].focus()};
  map.append(el);
 });
 const zone=data.zones[chosen-1], v=zone[period], box=by('stats');
 box.replaceChildren();
 const title=document.createElement('h3'); title.textContent='Zona '+chosen+(chosen===7?' · Centro':'');
 const list=document.createElement('table');
 const ratio=(n,d)=>d?n+' de '+d:'Sin datos';
 for(const [a,b] of [['Cuadros utilizables',ratio(zone.valid,data.pairs)],['Ventanas comparables',v.comparable],['Error en esta zona',level(v.meanAbsoluteError)],['Error en toda la toma',level(data[period].meanAbsoluteError)],['Error normalizado (pp)',level(v.meanAbsoluteChromaError)],['Localizaciones',ratio(zone.local.tracked,zone.local.tested)],['Correcciones locales',zone.local.corrected],['Ajuste medio (px)',level(zone.local.meanResidualPixels)],['Ubicaciones ambiguas',zone.local.ambiguous],['Cambios ≥0,5 atenuados',ratio(v.attenuated,v.informative)],['Cambios ≥0,5 invertidos',ratio(v.inverted,v.informative)],['Cambios débiles casi borrados',ratio(v.weakErased,v.weak)]]){
  const row=list.insertRow();row.insertCell().textContent=a;row.insertCell().textContent=b;
 }
 box.append(title,list);
}
function show(s){
 data=valid(s);chosen=7;by('source').textContent=(data===demo?'Ejemplo sintético del Mac':'Resumen local')+' · '+s.pairs+' pares · '+s.lost+' sin seguimiento · '+s.unstable+' con ajustes inestables · '+s.gaps+' saltos · '+(s.dropped+s.skipped)+' descartados u omitidos';
 update();
}
by('reset').onclick=()=>{epoch++;by('phonefile').value='';show(demo)};
by('period').onchange=update;
by('phonefile').onchange=async e=>{
 const input=e.currentTarget,file=input.files[0];if(!file)return;
 const token=++epoch;
 try{
  check(file.size<300000);const s=JSON.parse(await file.text());
  if(token===epoch)show(s);
 }catch{
  if(token===epoch){show(demo);by('source').textContent='Archivo incompatible. Se muestra de nuevo el ejemplo sintético del Mac.'}
 }finally{if(token===epoch)input.value=''}
};
show(demo);
})();
</script>"""

"""Una sola familia de desarrollo, fijada por metadatos antes de la inferencia.

Desde Research/Ciclos653 y con entorno.sh activo ejecutar "$P" -B luz659.py
Genera build/ciclos653/Luz659.html, autocontenido y utilizable sin conexión.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from banco630 import derive, origin
from datos602 import family as simulate
from dominio596 import XY
from objetivo608 import family

import banco653
from optica659 import generator

BANK = "e651deriva"
KEYS = ("llega", "mixta", "sombra")
DEST = banco653.WORK / "Luz659.html"


def select():
    start, count, _ = banco653.PLAN[BANK]
    for seed in range(start, start + count):
        if origin(start, seed) != "general":
            continue
        t90 = simulate("general", seed)[0][1]
        if 5 <= t90 <= 7:
            break
    else:
        raise ValueError("Falta un ejemplo de desarrollo en el intervalo")
    if seed != 11350003:
        raise ValueError("Cambió la familia preseleccionada")
    engine, shift = generator(seed)
    scenes, target = family(engine, seed, shift)
    ix = [next(i for i, r in enumerate(scenes) if r[0] == k) for k in KEYS]
    if scenes[ix[0]][1] != t90 or np.any(target[ix[2]]):
        raise ValueError("Referencia incompatible")
    z, q, pos = [np.stack([r[j] for r in scenes]).astype("f") for j in (3, 4, 5)]
    z, _ = derive(z, seed)
    meta = {
        "seed": seed,
        "t90": t90,
        "phase": np.asarray([scenes[i][2] for i in ix]).round(6).tolist(),
        "xy": XY[:13].round(6).tolist(),
    }
    return meta, (z[ix], q[ix], pos[ix]), target[ix]


def payload(predict, device):
    meta, args, ideal = select()
    control, regional = predict(*args, device=device)
    fields = {
        "camera": args[0][:, 20:, :13],
        "truth": ideal,
        "regional": regional,
        "control": control,
    }
    for key, field in fields.items():
        x = np.asarray(field, float)
        if x.shape != (3, 101, 13, 3) or not np.isfinite(x).all():
            raise ValueError("Mapa incompatible")
        # Añadir como sitio 14 la media en el espacio de los canales del lector.
        x = np.concatenate([x, x.mean(2, keepdims=True)], axis=2)
        meta[key] = (100 * np.expm1(x / 22)).round(5).tolist()
    return meta


def render(data, dest=DEST):
    result = Path(dest)
    if result.suffix.lower() != ".html" or result.is_symlink():
        raise ValueError("Se necesita una salida HTML")
    result.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(data, separators=(",", ":"), allow_nan=False)
    result.write_text(
        PAGE.replace("/*DATOS*/", raw.replace("<", r"\u003c")), encoding="utf-8"
    )
    return result


PAGE = r"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline';script-src 'unsafe-inline';base-uri 'none'">
<title>Capilar 659 · El color en 13 zonas</title>
<style>
:root{--ink:#143345;--mute:#486370;--line:#d7e4e6;--sea:#006c61;--slate:#496783;--violet:#7845ae}
*{box-sizing:border-box}
body{margin:0;background:#eff4f5;font:15px/1.42 -apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif;color:var(--ink);font-variant-numeric:tabular-nums}
main{max-width:1110px;margin:auto;padding:0 24px 25px}
header,.row,.brand,.toolbar,.scenes,.play,.measure,.legend,.hint,.info{display:flex;align-items:center;gap:10px}
header,.row,.measure,.hint,.info{justify-content:space-between}
header{padding:14px 0;border-bottom:1px solid #cededf}
.brand{font-size:18px;color:var(--sea);letter-spacing:-.5px}
header span{font-size:12px;font-weight:650;background:#deebed;border-radius:6px;padding:5px 9px}
h1,h2,h3,p{margin:0}
h1{font-size:clamp(26px,3.6vw,38px);line-height:1.12;letter-spacing:-.045em}
h2{font-size:18px;letter-spacing:-.025em}
h3{font-size:15px;line-height:1.25}
p,small,footer{color:var(--mute)}
p{font-size:14px}small,footer{font-size:13px}
.intro{margin:19px 0 15px}.intro p{margin-top:4px}
button,select,input{font:inherit;color:inherit;cursor:pointer;min-width:0}
select,button{font-size:14px;font-weight:610;border:1px solid #b8cbcf;background:white;border-radius:9px;padding:8px 12px}
button:hover,select:hover{border-color:var(--sea)}
button:focus-visible,select:focus-visible,input:focus-visible,summary:focus-visible,[tabindex]:focus-visible{outline:3px solid #227fa7;outline-offset:2px}
.toolbar{align-items:stretch;flex-wrap:wrap;margin-bottom:12px}
.scenes{padding:4px;background:#dfeaec;border-radius:11px;gap:3px;flex:auto}
.scenes button{padding:8px 13px;flex:1;white-space:nowrap;border:0;background:none;color:#43606d}
.scenes button[aria-pressed=true]{background:white;color:var(--sea);box-shadow:0 1px 4px #14334520}
label{display:flex;align-items:center;gap:7px;font-size:13px;color:var(--mute);font-weight:580}
select{color:var(--ink);padding:8px}
section{background:white;border:1px solid var(--line);border-radius:17px;padding:17px 19px 15px}
.info{background:#edf6f5;border-radius:9px;padding:10px 13px;line-height:1.3}
.info b{color:var(--sea);font-size:14px;white-space:nowrap}
.info p{font-size:13px}
.maps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:14px}
article{min-width:0;border-radius:11px;border:1px solid var(--line);background:linear-gradient(white,#f7fafb);padding:12px 13px 6px;color:var(--c)}
article:first-child{--c:var(--slate)}article:nth-child(2){--c:var(--sea)}article:last-child{--c:var(--violet)}
article svg{display:block;width:100%;height:168px;overflow:visible}
article output{font-weight:690;font-size:22px;letter-spacing:-.04em;white-space:nowrap}
.dash{display:block;flex:none;width:21px;border-top:3px solid var(--c)}
article:first-child .dash{border-top-style:dashed}
article:last-child .dash{border-top-style:dotted}
h3{display:flex;gap:7px;align-items:center}
.cell{cursor:pointer}
.cell circle{stroke:#34556839;stroke-width:1}
.cell.active circle,.cell:hover circle,.cell:focus-visible circle{stroke:#152e43;stroke-width:2.5}
.cell.active .halo{stroke:white;stroke-width:2}
.cell text{font-size:10px;text-anchor:middle;dominant-baseline:central;pointer-events:none;font-weight:600}
.cell .halo{stroke:none;fill:none}
.legend{justify-content:center;gap:12px;margin:13px 0 0}
.legend small{font-size:12px}.scale{flex:1;max-width:460px;min-width:120px}
#scale{height:10px;border-radius:6px}
.ticks{position:relative;height:20px;font-size:12px;color:var(--mute)}
.ticks span{position:absolute;top:2px;transform:translateX(-50%);white-space:nowrap}
.ticks span:first-child{transform:none}.ticks span:last-child{transform:translateX(-100%)}
.hint{border-top:1px solid var(--line);margin-top:10px;padding-top:12px}
.hint p{font-size:13px;margin-top:3px}
#plot{width:100%;display:block;touch-action:pan-y;cursor:crosshair}
.play{gap:10px;padding:3px 0 0}
.play button{line-height:1;min-height:37px}
#go{background:var(--sea);border-color:var(--sea);color:white;min-width:108px}
input[type=range]{flex:1;accent-color:var(--sea);margin:0;height:30px}
#time{font-weight:680;min-width:50px;white-space:nowrap}
.play span{display:flex;gap:5px}
#explore{font-size:13px;color:var(--mute);padding-top:10px}
#explore strong{color:var(--ink)}
details{border-top:1px solid var(--line);margin-top:13px;padding-top:10px}
summary{color:var(--sea);font-size:14px;cursor:pointer;font-weight:650}
details p{margin:9px 0;font-size:13px}
footer{font-size:12px;margin:11px 0}
@media(max-width:910px){
 .toolbar{display:grid;grid-template-columns:1fr 1fr}.scenes{grid-column:1/-1}
 .toolbar label select{flex:1}.measure{flex-direction:column;gap:2px}
 .maps{gap:8px}article{padding:10px 5px 3px}
}
@media(max-width:690px){
 main{padding:0 12px 16px}section{padding:12px;border-radius:12px}
 .intro{margin:16px 0 12px}.intro p{font-size:13px}
 .hint{align-items:start;gap:6px;flex-wrap:wrap}.hint p{font-size:12px}.hint label{width:100%}.hint select{flex:1}
 .info{flex-direction:column;align-items:start;gap:3px}
 .info b{order:-1}.toolbar label{display:grid;gap:3px}
 .legend{display:block;margin:8px 0}.legend small{display:block;text-align:center;margin-bottom:4px}.scale{max-width:none}
 .maps{gap:6px}article{padding:8px 1px 4px}
 .scenes button{font-size:13px;padding:8px 3px}.scenes{gap:1px}
 article output{font-size:18px}article svg{height:auto}
 h3{font-size:13px;gap:5px;justify-content:center}.dash{width:14px}
 select{font-size:13px}.play{gap:6px}
 .play button{padding:7px 10px}#go{min-width:82px;font-size:13px;padding:7px 6px}
 .cell text{font-size:11px}
}
@media(max-width:460px){
 header{padding:11px 0}.brand{font-size:16px}header span{font-size:11px}
 h3{font-size:12px;gap:4px}.dash{width:10px}
 .measure{gap:4px}.maps{gap:4px}article output{font-size:16px}
 .play{display:grid;grid-template-columns:auto 1fr auto}.play input{grid-column:1/-1;grid-row:1;width:100%}
 #time{text-align:center}.scenes button{white-space:normal;font-size:12px}
}
@media(max-width:375px){
 main{padding:0 7px 14px}section{padding:9px}header span{max-width:125px;text-align:center}
 h3{font-size:11px;flex-direction:column}.maps{gap:3px}
 .toolbar label{min-width:0}.toolbar select{padding:7px 3px}.intro p{font-size:12px}
}
</style>
</head>
<body>
<main>
<header><b class="brand"><svg width="28" height="28" viewBox="0 0 30 30" aria-hidden="true"><rect fill="#006b60" width="30" height="30" rx="9"/><path fill="none" stroke="white" stroke-linecap="round" stroke-width="2.6" d="M6 20 C15 20 10 10 18 10 H24"/></svg>Capilar 659</b><span>Laboratorio · Simulación</span></header>
<div class="intro"><h1>El color del pulpejo bajo otra luz</h1>
<p>Una misma familia, 13 zonas y tres escenas. Compara lo que registra la cámara con el cambio del tejido bajo luz fija.</p></div>
<div class="toolbar">
 <div class="scenes" role="group" aria-label="Escena simulada">
  <button data-scene="0" aria-pressed="true">Recuperación</button>
  <button data-scene="1" aria-pressed="false">Parcial con luz</button>
  <button data-scene="2" aria-pressed="false">Solo sombra</button>
 </div>
 <label>Canal<select id="channel"><option>Rojo / verde</option><option>Azul / verde</option><option>Verde</option></select></label>
 <label>Modelo<select id="method"><option value="regional">Regional</option><option value="control">De control</option></select></label>
</div>
<section>
 <div class="info"><p id="message"></p><b id="state"></b></div>
 <div class="maps">
  <article><div class="measure"><h3><span class="dash"></span>Cámara</h3><output id="v0"></output></div><svg id="m0" viewBox="0 0 170 168" role="group" aria-label="Color registrado por la cámara"></svg></article>
  <article><div class="measure"><h3><span class="dash"></span>Estimación</h3><output id="v1"></output></div><svg id="m1" viewBox="0 0 170 168" role="group" aria-label="Reconstrucción estimada bajo luz fija"></svg></article>
  <article><div class="measure"><h3><span class="dash"></span>Referencia</h3><output id="v2"></output></div><svg id="m2" viewBox="0 0 170 168" role="group" aria-label="Cambio de color programado en el tejido"></svg></article>
 </div>
 <div class="legend"><small id="legend"></small><div class="scale"><div id="scale"></div><div id="ticks" class="ticks"></div></div></div>
 <div class="hint"><div><h2 id="title"></h2><p>Elige un círculo para seguir esa zona. El 0 % corresponde al reposo.</p></div>
  <label>Medición<select id="zone"><option value="13">Media de 13 zonas</option></select></label>
 </div>
 <svg id="plot" role="img" aria-label="Evolución del cambio relativo desde la retirada"></svg>
 <div class="play">
  <button id="go">Reproducir</button>
  <output id="time" for="when"></output>
  <input id="when" type="range" min="0" max="100" step="1" value="50" aria-label="Tiempo desde la retirada">
  <span><button id="back" aria-label="Retroceder una décima de segundo">−</button><button id="next" aria-label="Avanzar una décima de segundo">+</button></span>
 </div>
 <p id="explore"></p>
 <details><summary>Qué significan los colores y el tiempo</summary>
 <p><strong>Escala de color.</strong> El azul indica una disminución del canal respecto al reposo, el blanco representa cero y el naranja indica un aumento. La escala no lineal de los mapas amplía los cambios pequeños cerca del cero. Es común a todas las escenas y modelos del canal elegido. Las curvas usan un eje vertical lineal adaptado a cada selección. Los tonos del mapa son ilustrativos y no representan el color natural de la piel.</p>
 <p><strong>Lectura.</strong> Cada canal mide el cambio relativo de rojo/verde, azul/verde o verde. A partir del cambio logarítmico simulado z se muestra 100 × (exp(z/22) − 1). En la media de las 13 zonas se promedian primero los valores logarítmicos. El porcentaje de color y el porcentaje de recuperación tisular son magnitudes distintas.</p>
 <p><strong>Referencia.</strong> El simulador conoce el cambio tisular bajo luz blanca constante antes del ruido y del procesamiento de cámara. La red observa una sola toma de hasta 10 segundos. La estimación puede utilizar datos posteriores al instante mostrado.</p>
 <p><strong>Modelos.</strong> Ambas estimaciones promedian dos redes. El control aprende el color medio. El modelo regional añade objetivos para la variación entre zonas, la consistencia ante cambios ópticos y la dirección del cambio en el tejido.</p>
 <p><strong>T90 simulado.</strong> La línea vertical de referencia indica el primer cruce programado del 90 % desde la retirada, solo en la escena de recuperación. El visor no emite un T90 estimado. Los mapas se actualizan cada 0,1 s y representan coordenadas simuladas del pulpejo.</p>
 <p id="sample"></p>
 </details>
</section>
<footer>Uso exclusivo de investigación. Un ejemplo de desarrollo no estima el rendimiento global ni demuestra eficacia en pacientes.</footer>
</main>
<script type="application/json" id="data">/*DATOS*/</script>
<script>
"use strict";
const el=s=>document.getElementById(s), txt=(k,s)=>el(k).textContent=s;
const data=JSON.parse(el("data").textContent);
const f=(x,n=2)=>x.toLocaleString("es-CL",{minimumFractionDigits:n,maximumFractionDigits:n});
const signed=(x,n=2)=>Math.abs(x)<.5/10**n?f(0,n):(x<0?"−":"+")+f(Math.abs(x),n);
const percent=x=>signed(x)+" %";
const names=["Cámara","Estimación","Referencia"];
const lines=["#496783","#006c61","#7845ae"];
const parts=["Rojo / verde","Azul / verde","Verde"];
let scene=0,channel=0,zone=13,frame=50,timer,layout;
const controls=[...document.querySelectorAll("[data-scene]")];
const series=()=>[data.camera,data[el("method").value],data.truth].map(a=>a[scene]);
const maps=Array.from({length:3},()=>[]);
const limits=[];
function svg(parent,type,attrs,text){
 const e=document.createElementNS("http://www.w3.org/2000/svg",type);
 for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);
 if(text!=null)e.textContent=text;
 parent.append(e);return e;
}
function init(){
 for(let k=0;k<3;k++){
  const all=[data.camera,data.truth,data.control,data.regional].flat(3).map(v=>v[k]);
  limits.push(Math.max(1,Math.ceil(Math.max(...all.map(Math.abs)))));
 }
 txt("sample","Familia "+data.seed+" de e651, grupo general y cámara con deriva de color. Se eligió la primera familia con T90 de 5 a 7 s antes de comparar las redes. La perturbación luminosa es la misma en las tres escenas.");
 for(let j=0;j<13;j++)el("zone").add(new Option("Zona "+(j+1)+(j===6?" · centro":""),String(j)));
 for(let i=0;i<3;i++){
  const panel=el("m"+i);
  svg(panel,"path",{d:"M7 163 L7 86 Q7 6 85 5 Q163 6 163 86 L163 163",fill:"#f2f6f7",stroke:"#c7d8dd","stroke-width":1.3});
  for(const path of ["M18 147 Q31 153 46 151","M124 151 Q139 154 152 147","M26 157 Q38 160 55 158","M115 158 Q130 160 144 157"])
   svg(panel,"path",{d:path,fill:"none",stroke:"#c8dadd","stroke-linecap":"round"});
  data.xy.forEach(([a,b],j)=>{
   const g=svg(panel,"g",{transform:"translate("+(85+90*a)+" "+(87+90*b)+")",class:"cell",role:"button",tabindex:i===0?0:-1});
   const title=svg(g,"title",{});
   svg(g,"circle",{r:15.5,class:"halo"});
   const circle=svg(g,"circle",{r:13.6}),label=svg(g,"text",{y:.25},j+1);
   const choose=()=>{el("zone").value=String(zone===j?13:j);update()};
   g.addEventListener("click",choose);
   g.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();choose()}});
   maps[i].push({g,circle,label,title});
  });
 }
}
function position(value){
 return Math.asinh(value/.3)/Math.asinh(limits[channel]/.3);
}
function color(value){
 const q=Math.abs(position(value));
 const a=[249,249,242],b=value<0?[20,77,144]:[206,78,15];
 const rgb=a.map((x,j)=>Math.round(x+(b[j]-x)*q));
 return ["rgb("+rgb.join(",")+")",q>(value<0 ? .69 : .84)?"white":"#113044"];
}
function legend(){
 const limit=limits[channel];
 const middle=Math.round(3*Math.sinh(.5*Math.asinh(limit/.3)))/10;
 el("scale").style.background="linear-gradient(90deg,"+Array.from({length:101},(_,i)=>color(.3*Math.sinh((i-50)/50*Math.asinh(limit/.3)))[0]).join(",")+")";
 el("ticks").replaceChildren();
 for(const val of [-limit,-middle,0,middle,limit]){
  const tick=document.createElement("span");
  tick.style.left=(50+50*position(val))+"%";tick.textContent=signed(val,Number.isInteger(val)?0:1)+" %";el("ticks").append(tick);
 }
 txt("legend","Cambio relativo de "+parts[channel].toLowerCase());
}
function plot(){
 const chart=el("plot"),w=Math.max(230,chart.getBoundingClientRect().width),h=w<540?192:184;
 chart.replaceChildren();chart.setAttribute("viewBox","0 0 "+w+" "+h);
 const left=41,right=w-14,top=25,bottom=h-28,values=series().map(a=>a.map(t=>t[zone][channel]));
 const all=[0,...values.flat()],lo=Math.floor(Math.min(...all)),hi=Math.ceil(Math.max(...all));
 const low=Math.min(-.25,lo),high=Math.max(.25,hi);
 const x=t=>left+t*(right-left)/10,y=v=>bottom-(v-low)*(bottom-top)/(high-low);
 const draw=(x1,y1,x2,y2,stroke,props={})=>svg(chart,"line",{x1,y1,x2,y2,stroke,...props});
 const label=(tx,ty,v,props={})=>svg(chart,"text",{x:tx,y:ty,fill:"#4b6272","font-size":11,"text-anchor":"middle",...props},v);
 const extent=high-low,step=extent<=2 ? .5 : extent<=5 ? 1 : extent<=10 ? 2 : extent<=20 ? 4 : Math.ceil(extent/5);
 for(let k=Math.ceil(low/step)*step;k<=high;k+=step){
  draw(left,y(k),right,y(k),k===0?"#acc2cb":"#e1eaec");
  label(left-6,y(k)+4,signed(k,Number.isInteger(k)?0:1)+" %",{"text-anchor":"end"});
 }
 for(let k=0;k<=10;k+=2)label(x(k),bottom+18,k+" s");
 if(scene===0){
  const tx=x(data.t90);
  draw(tx,top-3,tx,bottom,"#8265a8",{"stroke-dasharray":"3 4"});
  label(tx,14,"T90 sim. "+f(data.t90)+" s",{fill:lines[2],"font-weight":620});
 }
 values.forEach((a,i)=>{
  const d=a.map((v,t)=>(t===0?"M":"L")+x(t/10).toFixed(2)+" "+y(v).toFixed(2)).join(" ");
  svg(chart,"path",{d,fill:"none",stroke:lines[i],"stroke-width":i===1?2.8:2.3,"stroke-dasharray":["7 4","none","2 4"][i],"stroke-linecap":"round","stroke-linejoin":"round"});
 });
 const marker=draw(0,top,0,bottom,"#253c4d",{"stroke-width":1.15});
 const dots=lines.map(c=>svg(chart,"circle",{r:4.4,fill:c,stroke:"white","stroke-width":1.6}));
 layout={x,y,values,marker,dots,left,right};
 tick(frame);
}
function tick(index){
 frame=Math.max(0,Math.min(100,Math.round(index)));
 el("when").value=frame;
 txt("time",f(frame/10,1)+" s");
 el("when").setAttribute("aria-valuetext",f(frame/10,1)+" segundos desde la retirada");
 const {x,y,values,marker,dots}=layout, cx=x(frame/10);
 marker.setAttribute("x1",cx);marker.setAttribute("x2",cx);
 series().forEach((a,i)=>{
  const value=values[i][frame];
  txt("v"+i,percent(value));
  dots[i].setAttribute("cx",cx);dots[i].setAttribute("cy",y(value));
  maps[i].forEach(({g,circle,label,title},j)=>{
   const val=a[frame][j][channel],shade=color(val);
   circle.setAttribute("fill",shade[0]);label.setAttribute("fill",shade[1]);
   g.classList.toggle("active",zone===j);g.setAttribute("aria-pressed",zone===j);
   title.textContent=names[i]+" · Zona "+(j+1)+" · "+percent(val);
   g.setAttribute("aria-label",title.textContent);
  });
 });
 const ref=values[2][frame],diff=values.map(a=>Math.abs(a[frame]-ref));
 const phase=scene===2?"Sin cambio tisular programado.":"Recuperación simulada del tejido · "+f(100*data.phase[scene][frame],1)+" %.";
 txt("explore",phase+" Diferencia absoluta de color frente a la referencia · Cámara "+f(diff[0])+" pp · Estimación "+f(diff[1])+" pp. Las diferencias se expresan en puntos porcentuales.");
}
function update(){
 channel=el("channel").selectedIndex;zone=Number(el("zone").value);
 controls.forEach((b,i)=>b.setAttribute("aria-pressed",scene===i));
 const partial=100*Math.max(...data.phase[1]);
 txt("message",["La cámara registra a la vez el cambio de luz y la recuperación del tejido.","La luz compensa parte del color que falta. El tejido se detiene al "+f(partial,1)+" % de recuperación.","La sombra cambia lo que registra la cámara. El color del tejido permanece en reposo."][scene]);
 txt("state",["T90 simulado · "+f(data.t90)+" s","Sin cruce del 90 %","Sin relleno tisular"][scene]);
 txt("title",parts[channel]+" · "+(zone===13?"Media de las 13 zonas":"Zona "+(zone+1))+" desde la retirada");
 legend();plot();
}
function stop(){clearInterval(timer);timer=null;txt("go","Reproducir")}
controls.forEach((b,i)=>b.addEventListener("click",()=>{stop();scene=i;update()}));
document.querySelectorAll("select").forEach(e=>e.addEventListener("change",update));
el("when").addEventListener("input",e=>{stop();tick(+e.target.value)});
el("back").onclick=()=>{stop();tick(frame-1)};
el("next").onclick=()=>{stop();tick(frame+1)};
el("go").onclick=()=>{
 if(timer){stop();return}
 if(frame===100)tick(0);
 txt("go","Pausar");
 const start=performance.now()-frame*100;
 timer=setInterval(()=>{tick((performance.now()-start)/100);if(frame>=100)stop()},50);
};
el("plot").addEventListener("click",e=>{
 stop();const x=e.clientX-el("plot").getBoundingClientRect().left;
 tick(100*(x-layout.left)/(layout.right-layout.left));
});
document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
window.addEventListener("resize",plot);
init();update();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--salida", type=Path, default=DEST)
    cli.add_argument("--device", default="cpu")
    args = cli.parse_args()
    import torch

    from inferir654 import maps

    torch.set_num_threads(1)
    print(render(payload(maps, args.device), args.salida))

#!/usr/bin/env python3
"""Generar el visor HTML sin red, solo a partir del banco numérico sintético."""
import argparse
from bisect import bisect_left
import gzip
import json
from pathlib import Path

from auditar286 import HERE, MODES, fit, clocks, correct, equivalent, track, evaluate, verify
from pruebas286 import alternative


def curves():
    bank=json.loads(gzip.decompress((HERE/"Banco286.json.gz").read_bytes()))
    report=json.loads((HERE/"Resultados.json").read_bytes())["cases"]
    profile=fit(bank["escalera"])
    targets,knots,_,floor=profile
    output={}
    for name in MODES[1:]:
        record=report[name]
        verify(evaluate(profile,name,bank[name])[0],record,name)
        points,reference,_,radius=clocks(name,bank[name])
        direct=track([(t,g[0]) for t,g,_ in points],2.2,None,radius)[2]
        times=[t for t,_ in direct]
        def interpolate(values):
            ts=[t for t,_ in values]
            result=[]
            for t in times:
                k=bisect_left(ts,t)
                if not 0<k<len(ts):
                    result.append(None)
                    continue
                (u,x),(v,y)=values[k-1:k+1]
                result.append(round(100*(x+(t-u)*(y-x)/(v-u)),3))
            return result

        data=dict(time=[round(t,5) for t in times],
                  original=[round(100*x,3) for t,x in direct],
                  external=interpolate(track(reference,1,3,.00265)[2]),record=record)
        if record["state"]=="compared":
            fixed=[(t,correct(g,targets)) for t,g,_ in points if -1.9<=t<=10.06]
            lut=[(t,equivalent(x,knots)) for t,x in fixed]
            data["mapped"]=[round(x*100,3) for t,x in track(lut,2.2,None,radius,floor)[2]]
        if name=="local":
            trigger=round(-reference[0][0]*1e6)
            alt=[((row["us"]-trigger)/1e6,row["counts"]-40) for row in alternative()["rows"]]
            data["twin"]=interpolate(track(alt,1,3,.00265)[2])
        output[name]=data
    return output


PAGE='''<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Capilar 286 · Una cámara, dos explicaciones</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f1f6f4;color:#132f3a;font:16px/1.45 system-ui}
main{max-width:1040px;margin:auto;padding:22px}header,.buttons,.line{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
header{justify-content:space-between;border-bottom:1px solid #bbcfcc;padding-bottom:13px}header strong{font-size:20px}
small{color:#446372}h1{font:700 clamp(24px,4.2vw,34px)/1.15 system-ui;letter-spacing:-.8px;margin:22px 0 10px}
section{background:white;border:1px solid #d5e5e3;border-radius:15px;padding:18px}
select,button{padding:10px 13px;font:inherit;font-weight:600;color:#164251;background:white;border:1px solid #b7cdcc;border-radius:8px;max-width:100%}
button{cursor:pointer}button[aria-pressed=true]{background:#006b61;color:white;border-color:#006b61}.buttons{justify-content:space-between}.line{font-size:14px;padding:16px 0 0}
.line span:before{content:"";display:inline-block;width:22px;border-top:3px solid;vertical-align:middle;margin-right:6px}
svg{display:block;width:100%;margin:10px 0}text{font-size:15px;fill:#466675}article{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
article div{background:#f1f6f5;padding:13px;border-radius:9px}b{display:block;font-size:19px}footer{color:#416073;font-size:14px;margin:14px 0}
@media(max-width:620px){main{padding:12px}section{padding:10px}article{grid-template-columns:1fr}article div{padding:8px}b{font-size:16px}.line{font-size:13px;gap:8px}svg{width:660px}.scroll{overflow:auto}}
</style>
<main>
<header><strong>Capilar 286</strong><small>Laboratorio · 13 verificaciones sintéticas</small></header>
<h1 id="headline"></h1><p id="lead"></p>
<section>
<div class="buttons"><select id="case" aria-label="Escenario"></select><button id="zoom" aria-pressed="true">Ampliar el 90 %</button></div>
<div class="line"><span style="color:#6045b0">Fotodiodo simulado</span><span style="color:#aa5504">Directa</span><span style="color:#006b61" id="cal">Calibrada</span><span style="color:#2460ab" id="alt">Fotodiodo alternativo</span></div>
<div class="scroll"><svg id="chart" viewBox="0 0 900 282" role="img" aria-label="Avance normalizado durante diez segundos"></svg></div>
<article><div>Fotodiodo<b id="ref"></b></div><div>Directa<b id="raw"></b></div><div>Calibrada<b id="final"></b></div></article>
<p id="note"></p>
</section>
<footer>El eje horizontal empieza en el disparo eléctrico. Se registra el inicio de los primeros 200 ms continuos al 90 % o más del cambio de luz. Los tiempos corresponden al patrón de banco. Los testigos no demuestran la identidad del tejido ni la recuperación de una persona.</footer>
</main>
<script>
const DATA=__VALUES__;
const names={local:"Deriva solo en el centro",ganancia:"Cambio de ganancia",deriva:"Deriva común",testigo:"Un testigo alterado",obstruccion:"Tres testigos tapados",lento:"Lento",rapido:"Rápido",tardio:"Tardío",detenido89:"Detención al 89 %",detenido895:"Detención al 89,5 %",reanudado:"Pausa y reanudación",minimo91:"Meseta al 91 %",transferencia:"Respuesta tonal distinta"};
const el=id=>document.getElementById(id),menu=el("case");
Object.entries(names).forEach(([k,v])=>menu.add(new Option(v,k)));
const fmt=x=>x.toFixed(3).replace(".",",");
let zoom=true;
function draw(){
const k=menu.value,d=DATA[k],r=d.record,twin=!!d.twin;
const labels={uncertain:"Incierto",below:"Sin cruce",recross:"Retroceso"};
function stamp(x,camera){
if(!x)return "Sin estimación";
if(x.state!=="sustained")return labels[x.state];
return fmt(x.nominalMS/1000)+" s"+(camera&&r.reference.state!=="sustained"?" · espurio":"");
}
el("headline").textContent=twin?"Una cámara, dos explicaciones":names[k];
el("lead").textContent=twin?"El mismo verde de cámara admite dos explicaciones. Con una deriva local, la luz se detiene al 89 %. Si la luz cambia sin esa deriva, cruza el 90 % a los 5,558 s. Las trazas de cámara son idénticas.":"Una escalera de 20 niveles fija la respuesta tonal antes de esta prueba. Seis parches independientes ayudan a compensar cambios de iluminación comunes.";
el("ref").textContent=stamp(r.reference,false);el("raw").textContent=stamp(r.direct.crossing,true);el("final").textContent=stamp(r.calibrated?.crossing,true);
el("note").textContent=twin?"Las curvas verde y azul se superponen casi por completo. Los cruces se consideran espurios respecto de la referencia violeta, que se detuvo al 89 %.":!r.calibrated?"La cámara pierde tres testigos. La calibración se abstiene.":k==="transferencia"?"La respuesta tonal cambia después de calibrar. La tabla aprendida empeora el resultado.":"En el borde del 90 %, el error medio absoluto de avance pasa de "+fmt(r.direct.edgeMAE)+" a "+fmt(r.calibrated.edgeMAE)+" puntos porcentuales.";
el("alt").hidden=!twin;el("cal").hidden=!d.mapped;
el("zoom").textContent=zoom?"Ver curva completa":"Ampliar el 90 %";el("zoom").setAttribute("aria-pressed",String(zoom));
let ticks=zoom?[80,85,90,95,100,105]:[0,20,40,60,80,90,100];
let X=t=>65+80*t,Y=y=>236-218*(y-ticks[0])/(ticks[ticks.length-1]-ticks[0]);
let out='<defs><clipPath id="inside"><rect x="65" y="15" width="800" height="222"/></clipPath></defs>';
for(let y of ticks){out+='<text x="55" y="'+(Y(y)+5)+'" text-anchor="end">'+y+' %</text><path stroke="'+(y===90?"#38566a":"#dce8e6")+'" stroke-dasharray="'+(y===90?"5 4":"none")+'" d="M65 '+Y(y)+'h800"/>'}
for(let x=0;x<=10;x++){out+='<text x="'+X(x)+'" y="266" text-anchor="middle">'+x+' s</text>'}
for(let [key,c,dash] of [["original","#b55c0a","none"],["mapped","#007669","none"],["external","#6045b0","7 4"],["twin","#2460ab","3 4"]]){
if(!d[key])continue;
let path=d[key].map((y,i)=>y===null?"":((i===0||d[key][i-1]===null)?"M":"L")+X(d.time[i]).toFixed(2)+" "+Y(y).toFixed(2)).join(" ");
out+='<path fill="none" stroke="'+c+'" stroke-width="2.5" stroke-dasharray="'+dash+'" clip-path="url(#inside)" d="'+path+'"/>';
}
el("chart").innerHTML=out;
}
menu.onchange=draw;el("zoom").onclick=()=>{zoom=!zoom;draw()};draw();
</script></html>'''


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    args.output.write_text(PAGE.replace("__VALUES__",json.dumps(curves(),separators=(",",":"))))

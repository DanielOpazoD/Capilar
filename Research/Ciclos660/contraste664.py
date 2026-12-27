"""Tres comparaciones reproducibles del examen 664. Ejecutar tras cargar entorno.sh."""

import csv
import json

import numpy as np
import torch
from adversario618 import adapt
from banco630 import derive, origin
from objetivo608 import family
from optica659 import generator

from banco660 import EXAM, WORK
from inferir661 import predict


def example(rows, r, label):
    rep, camera, seed = r["replica"], r["condicion"], int(r["grupo"])
    start, count = EXAM[rep]
    offset = seed - start
    if not (0 <= offset < count and origin(start, seed) == "general"):
        raise ValueError("Familia incorrecta")
    k, shift = generator(seed)
    fam, target = family(k, seed, shift)
    z, q, pos = [np.stack([a[j] for a in fam]).astype("f") for j in (3, 4, 5)]
    if camera == "tono":
        z = adapt(z, seed).astype("f")
    elif camera == "deriva":
        z, _ = derive(z, seed)
    elif camera != "base":
        raise ValueError(camera)
    path = WORK / (rep + camera) / f"raw{offset // 128 * 128:05d}.npz"
    if path.exists():
        lo = offset % 128 * 8
        with np.load(path, allow_pickle=False) as f:
            for a, key in zip((z, q, pos), ("z", "q", "pos"), strict=True):
                np.testing.assert_array_equal(a, f[key][lo : lo + 8])
    takes = []
    for i in (0, 6):
        (row,) = [
            a
            for a in rows
            if a["replica"] == rep
            and a["condicion"] == camera
            and a["id"] == f"{seed}.{i}"
        ]
        case, t, ref = fam[i][:3]
        # Reconstruir el porcentaje a partir del mapa óptico ANTES de la luz.
        # 596 normaliza cada zona y 590 pondera por su amplitud inicial.
        a = np.linalg.norm(target[i].astype(float), axis=-1)
        phase = 1 - (a / a[:1]).mean(1) if k == "596" else 1 - a.sum(1) / a[0].sum()
        np.testing.assert_allclose(phase, ref, atol=1e-6)
        if (
            case != row["caso"]
            or float(row["T90"] or 0) != t
            or (i == 6 and phase.max() >= 0.9)
        ):
            raise ValueError("Referencia incompatible")
        if i == 0 and abs(np.interp(0.9, ref, np.arange(101) / 10) - t) > 0.1:
            raise ValueError("Cruce incoherente")
        feats, curves = predict(z[i : i + 1], q[i : i + 1], pos[i : i + 1])
        if not feats["ok"][0]:
            raise ValueError("Entrada no válida")
        data = np.stack([ref, *curves[0, :, :2].T])
        takes.append(
            {
                "t": t or None,
                "lines": np.round(data * 100, 4).tolist(),
                "values": [
                    float(row[j]) if row[j] else None for j in ("657P", "663C", "663L")
                ],
            }
        )
    return {
        "name": label,
        "source": f"{rep} · {camera} · {seed}",
        "initial": int(r["caso"] == "mixta"),
        "takes": takes,
    }


def examples():
    with (WORK / "Predicciones664.csv").open() as f:
        rows = [
            r
            for r in csv.DictReader(f)
            if r["origen"] == "general" and r["caso"] in ("llega", "mixta")
        ]
    for label, fn in [
        (
            "01 · Nuevo acierto de 663C",
            lambda r: (
                r["caso"] == "llega"
                and not r["657P"]
                and r["663C"]
                and abs(float(r["663C"]) - float(r["T90"])) < 0.5
            ),
        ),
        (
            "02 · Falsa alarma persistente",
            lambda r: r["caso"] == "mixta" and r["657P"] and r["663C"],
        ),
        (
            "03 · Nueva falsa alarma de 663L",
            lambda r: r["caso"] == "mixta" and not r["657P"] and r["663L"],
        ),
    ]:
        r = next((r for r in rows if fn(r)), None)
        if r:
            yield example(rows, r, label)


PAGE = r"""<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Capilar 664 · Recuperación y luz</title>
<style>
*{box-sizing:border-box}body{background:#f1f6f6;color:#193748;font:16px/1.4 system-ui,sans-serif;margin:auto;width:min(960px,96%);padding:20px 0}header,nav,.row,.pair{display:flex;align-items:center;gap:10px;justify-content:space-between;flex-wrap:wrap}header{font-weight:700;color:#076962;font-size:.91rem}h1{font-size:clamp(24px,4vw,34px);margin:18px 0 4px;letter-spacing:-.03em}p{margin:6px 0 16px}p,footer,small{color:#466476}main{background:white;border:1px solid #d3e1e1;border-radius:18px;padding:clamp(10px,3vw,24px)}button,select{max-width:100%;font:inherit;font-weight:650;border-radius:9px;border:1px solid #c4d5d6;background:white;color:inherit;cursor:pointer;padding:10px 13px}button[aria-pressed=true]{background:#006b62;color:white;border-color:#006b62}small{display:block;margin:10px 0}#legend,#cards{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}#cards{grid-template-columns:repeat(4,1fr);margin:14px 0 10px}article{font-size:.9em;padding:10px;background:#f1f6f6;border-radius:9px}article b{display:block;font-size:1.28em;margin-top:3px}.bad{color:#9b3f16;background:#fff2e8}.good{color:#006b62;background:#e6f5ef}svg{display:block;width:100%;height:clamp(238px,29vw,296px);font:12px system-ui;color:#506779}input{width:100%;margin:0;accent-color:#006b62;cursor:pointer;height:26px}label{font-weight:650}footer{font-size:.88em;margin:12px 3px}main p{margin:8px 0 0;font-size:.93em}output{font-variant-numeric:tabular-nums;font-weight:bold}
@media(max-width:650px){body{font-size:14px}#cards{grid-template-columns:1fr 1fr}article{padding:7px}button,select{padding:9px 7px}select{width:100%}.pair{width:100%;gap:5px}.pair button{flex:1}#legend{gap:4px;font-size:13px}#legend article{font-size:12px}}
</style>
<header><span>Capilar 664</span><span>Simulación · Grupo general</span></header>
<h1>¿El tejido llegó al 90 %?</h1>
<p>Compara dos tomas de una misma familia. En la mixta, el tejido se recupera solo en parte y la luz imita el cambio de color restante.</p>
<main>
<nav><select id="pick" aria-label="Ejemplo"></select><div class="pair"><button id="yes">Llega al 90 %</button><button id="mix">Mixta</button></div></nav>
<small id="source"></small>
<div id="legend"></div>
<svg id="chart" role="img" aria-label="Recuperación del tejido y dos hipótesis de la red 661, en porcentaje, de cero a diez segundos"></svg>
<div class="row"><label for="time">Tiempo desde la retirada</label><output id="stamp" for="time"></output></div>
<input type="range" id="time" min="0" max="100" step="1" value="80">
<div id="cards"></div>
<p id="note"></p>
</main>
<footer>Las dos hipótesis de 661 usan la misma toma completa. Mover el cursor permite inspeccionar la reconstrucción retrospectiva. Los porcentajes indican recuperación del color. El T90 de referencia es el primer cruce del 90 % programado por el simulador. Los lectores deciden por separado si entregan una cifra. 663C es candidato experimental.</footer>
<footer>Primera coincidencia de cada criterio en Predicciones664.csv frente a 657P. Un acierto exige error absoluto inferior a 0,5 s. Estos ejemplos seleccionados no estiman el rendimiento global ni constituyen validación clínica.</footer>
<script>
const data=__DATA__,el=id=>document.getElementById(id),pick=el("pick"),slider=el("time"),chart=el("chart");
const fmt=(v,n=2)=>v.toFixed(n).replace(".",","),sec=v=>v===null?"Sin cifra":fmt(v)+" s";
const colors=["#006b62","#5450ae","#aa5013"],names=["Simulador","Completa · 661","Limitada · 661"];
data.forEach(({name},i)=>pick.add(new Option(name,i)));
let kind=0;
function show(i){
 kind=i;
 let ex=data[pick.value],r=ex.takes[i];
 el("yes").setAttribute("aria-pressed",i===0);
 el("mix").setAttribute("aria-pressed",i===1);
 el("source").textContent="Familia simulada · "+ex.source;
 el("cards").innerHTML=[r.t,...r.values].map((v,j)=>{
 const title=["T90 de referencia","657P","663C · candidato","663L"][j];
 const color=j&&v?(i?"bad":Math.abs(v-r.t)<.5?"good":""):"";
 const label=j===0&&i?"Sin cruce":sec(v);
 return '<article class="'+color+'">'+title+'<b>'+label+'</b>'+(j&&i&&v?"Falsa alarma":"")+'</article>';
 }).join("");
 el("note").textContent=i?"El tejido alcanza como máximo el "+fmt(Math.max(...r.lines[0]),1)+" %. Cualquier tiempo informado para esta toma es una falsa alarma.":"La línea vertical verde señala el T90 programado. La lectura puede diferir del cruce de la curva estimada.";
 draw()
}
function draw(){
 const r=data[pick.value].takes[kind],n=Number(slider.value),w=chart.clientWidth,h=chart.clientHeight,x=t=>40+(w-57)*t/10,y=p=>17+(h-47)*(1-p/100);
 el("stamp").textContent=fmt(n/10,1)+" s";
 slider.setAttribute("aria-valuetext",el("stamp").textContent);
 el("legend").innerHTML=r.lines.map((a,k)=>'<article style="color:'+colors[k]+';border-top:3px '+["solid","dashed","dotted"][k]+'">'+names[k]+'<b>'+fmt(a[n],1)+' %</b></article>').join("");
 const line=(a,b,c,d,col,pattern="")=>'<line x1="'+a+'" y1="'+b+'" x2="'+c+'" y2="'+d+'" stroke="'+col+'" stroke-dasharray="'+pattern+'"/>';
 const text=(a,b,title,anchor="middle")=>'<text x="'+a+'" y="'+b+'" fill="currentColor" text-anchor="'+anchor+'">'+title+'</text>';
 let s="";
 for(const p of [0,25,50,75,90,100])s+=line(x(0),y(p),x(10),y(p),p===90?"#6c7a80":"#dce6e6",p===90?"4 3":"")+text(35,y(p)+4,p+"%","end");
 for(let t=0;t<=10;t+=2)s+=text(x(t),h-9,t+" s");
 if(r.t)s+=line(x(r.t),y(0),x(r.t),y(90),colors[0],"5 3")+'<circle cx="'+x(r.t)+'" cy="'+y(90)+'" r="5" stroke="white" fill="'+colors[0]+'"/>';
 s+=line(x(n/10),y(0),x(n/10),y(100),"#273a49");
 r.lines.forEach((a,k)=>{
 s+='<polyline fill="none" stroke="'+colors[k]+'" stroke-width="'+[3,2.5,2.5][k]+'" stroke-dasharray="'+["","8 4","2 4"][k]+'" points="'+a.map((p,j)=>x(j/10)+","+y(p)).join(" ")+'"/>';
 s+='<circle cx="'+x(n/10)+'" cy="'+y(a[n])+'" r="4" stroke="white" fill="'+colors[k]+'"/>';
 });
 chart.innerHTML=s;
}
pick.onchange=()=>show(data[pick.value].initial);
el("yes").onclick=()=>show(0);el("mix").onclick=()=>show(1);slider.oninput=draw;window.onresize=draw;
pick.onchange();
</script></html>"""

if __name__ == "__main__":
    torch.set_num_threads(1)
    data = list(examples())
    if len(data) < 2:
        raise ValueError("Faltan ejemplos")
    payload = json.dumps(
        data, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).replace("<", r"\u003c")
    dest = WORK / "Contraste664.html"
    dest.write_text(PAGE.replace("__DATA__", payload), encoding="utf8")
    print(dest)

"""Genera un informe autónomo. Usa las tres tablas de resultados de 674."""

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GROUPS = {
    "total": "Todas las tomas",
    "antes6": "Menos de 6 s",
    "lentas": "De 6 a 8 s",
    "desde75": "De 7,5 a 8 s",
    "mezcla630": "Mezcla 630",
    "luzNueva": "Luz nueva",
    "general": "Grupo general",
    "otrasLuces": "Otras luces",
    "copias": "Copias",
    "factorial": "Diseño factorial",
    "borde": "Borde",
    "base": "Exposición de base",
    "tono": "Cambio de tono",
    "deriva": "Deriva",
}


def read_study(study):
    groups = {key: {"name": value} for key, value in GROUPS.items()}
    with (HERE / f"{study}674.csv").open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            key = row.pop("grupo")
            model = row.pop("modelo")
            if model not in ("663C", "674") or model in groups[key]:
                raise ValueError("Modelo inesperado o repetido")
            values = {k: float(v) if v else None for k, v in row.items()}
            if values["aciertos"] + values["errores"] != values["cifras"]:
                raise ValueError("Balance de aciertos inconsistente")
            groups[key][model] = values
    for group in groups.values():
        for field in ("familias", "llegadas", "controles", "tardias"):
            if group["663C"][field] != group["674"][field]:
                raise ValueError("Los modelos requieren los mismos denominadores")
    return groups


def data():
    studies = {key: read_study(key) for key in ("Conjunto", "Balance", "Replica")}
    for key in GROUPS:
        for model in ("663C", "674"):
            combined, exam, replica = (s[key][model] for s in studies.values())
            for field in (
                "familias",
                "llegadas",
                "cifras",
                "aciertos",
                "errores",
                "controles",
                "fp",
                "tardias",
                "anticipadas",
            ):
                if combined[field] != exam[field] + replica[field]:
                    raise ValueError(f"Descuadre del conjunto en {key}, {field}")
    return json.dumps(studies, ensure_ascii=False, allow_nan=False).replace(
        "<", r"\u003c"
    )


PAGE = r"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Capilar 674 · Comparación con 663C</title>
<style>
:root{--ink:#142f3d;--muted:#4b6571;--green:#05695e;--bad:#99410b;--line:#d5e1e3;--paper:#f3f7f6}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.52 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main{width:min(1060px,94%);margin:auto;padding:20px 0 40px}
header,.lead,.pair,.metric,.row{display:flex;align-items:center;justify-content:space-between;gap:12px}
header{border-bottom:1px solid var(--line);padding-bottom:15px}
header b{display:flex;align-items:center;gap:10px;font-size:19px}
header span{color:var(--green);font-weight:600;font-size:14px}
h1,h2,p{margin:0}
.filters{display:flex;gap:12px;flex-wrap:wrap}
@media(max-width:940px){.lead{display:block}.filters{margin-top:12px}.filters label{margin:0;flex:1 0 200px}}
h1{font-size:clamp(28px,4vw,40px);letter-spacing:-.042em;line-height:1.12;margin-bottom:10px}
h2{font-size:19px;letter-spacing:-.025em;margin-bottom:10px}
.lead{margin:28px 0 18px;align-items:end}
p,small,.note{color:var(--muted)}
label,small,.note{font-size:14px}
label{font-weight:600}
select{font:inherit;padding:9px 32px 9px 12px;color:var(--ink);background:white;border-radius:8px;border:1px solid #8fa7aa;display:block;margin-top:4px;width:100%;min-height:44px}
button:focus-visible,select:focus-visible{outline:3px solid #136995;outline-offset:3px}
.summary{background:var(--ink);color:white;padding:20px 24px;display:grid;grid-template-columns:repeat(3,1fr);border-radius:14px;gap:16px}
.summary div+div{border-left:1px solid #53717b;padding-left:24px}
.summary strong{display:block;font-size:clamp(26px,4vw,37px);letter-spacing:-.04em}
.summary small{display:block;color:#d3e8eb}
.summary span{font-weight:600}
.cards{display:grid;grid-template-columns:1.22fr 1fr;gap:16px;margin:16px 0}
article,section{padding:21px;background:white;border:1px solid var(--line);border-radius:14px}
.row{margin-top:17px}
.track{background:#e6edee;height:13px;border-radius:5px;overflow:hidden;margin:6px 0}
.fill{display:block;height:100%;background:#43677d}
.fill.new{background:var(--green)}
.caption{margin-top:14px;font-size:14px}
.metric{border-bottom:1px solid var(--line);padding:9px 0}
.metric:last-child{border-bottom:0}
.metric b{text-align:right}
.good{color:var(--green)}.bad{color:var(--bad)}
section{margin-bottom:16px}
table{width:100%;border-collapse:collapse;text-align:right}
th,td{padding:10px 6px;border-bottom:1px solid var(--line)}
th:first-child,td:first-child{text-align:left;padding-left:0}
thead{color:var(--muted);font-size:14px}
tbody th{font-weight:500}
button{background:transparent;border:0;color:var(--green);font:inherit;font-weight:600;padding:10px 3px;cursor:pointer;text-align:left;text-decoration:underline;text-underline-offset:3px}
.compare th{padding:0}
.compare tr[aria-current=true]{background:#eaf5f2}
footer{font-size:14px;color:var(--muted)}
@media(max-width:730px){
.lead{display:block;margin:20px 0 12px}label{display:block;margin-top:12px}
.cards{grid-template-columns:1fr;gap:12px;margin:12px 0}
.summary{grid-template-columns:1fr;padding:14px 16px;gap:10px}
.summary div{display:grid;grid-template-columns:1fr auto;align-items:center;gap:0 8px}
.summary div+div{border:0;padding:9px 0 0;border-top:1px solid #53717b}
.summary strong{grid-row:1/3;grid-column:2;font-size:25px}
.summary small{font-size:13px}
article,section{padding:15px}
thead,table{font-size:14px}th,td{padding:9px 4px}
header span{font-size:12px}header b{font-size:16px}
}
@media(max-width:410px){.compare td,.compare th{font-size:13px}article,section{padding:12px}body{font-size:15px}.summary strong{font-size:22px}}
</style></head>
<body><main>
<header><b><svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="9" fill="#05695e"/><path d="M6 22C16 22 11 10 22 10H26" stroke="white" fill="none" stroke-width="3" stroke-linecap="round"/></svg>Capilar 674</b><span>Investigación · Simulación</span></header>
<div class="lead"><div><h1>¿Qué cambió frente a 663C?</h1><p id="sample"></p></div>
<div class="filters">
<label>Estudio<select id="study"><option value="Conjunto">Conjunto</option><option value="Balance">Examen inicial</option><option value="Replica">Réplica</option></select></label>
<label>Grupo de comparación<select id="group"></select></label></div></div>
<noscript>Activa JavaScript para ver los resultados guardados en este archivo.</noscript>
<div id="result" aria-live="polite" aria-atomic="true"></div>
<section><h2>¿Dónde mejora y dónde retrocede?</h2>
<p class="note">Elige un grupo para ver su detalle arriba. Un cambio positivo en el error significa que 674 se alejó del tiempo simulado. Algunos grupos se superponen.</p>
<table class="compare"><thead><tr><th>Grupo</th><th>Cambio en aciertos</th><th>Cambio en error medio</th></tr></thead><tbody id="groups"></tbody></table></section>
<footer>Fuente · <span id="file"></span>. El conjunto reúne el examen inicial y la réplica. Las familias reúnen tomas relacionadas. Los resultados describen simulaciones y carecen de validación clínica.</footer>
</main>
<script>
const studies=__DATA__, by=id=>document.getElementById(id), pick=by("group"), study=by("study");
study.value="Conjunto";
const num=(n,d=0)=>n.toLocaleString("es-CL",{minimumFractionDigits:d,maximumFractionDigits:d});
const signed=(v,d=0)=>(v>0?"+":v<0?"−":"")+num(Math.abs(v),d);
const change=v=>signed(v*1000,2)+" ms";
const pct=v=>num(v*100,1)+" %";
const tone=v=>v<0?"bad":v>0?"good":"";
const count=(n,d)=>d?num(n)+" / "+num(d):"—";
const head=(label,value,detail)=>`<div><span>${label}</span><strong>${value}</strong><small>${detail}</small></div>`;
const row=(label,x,y)=>`<tr><th scope="row">${label}</th><td>${x}</td><td>${y}</td></tr>`;
const metric=(label,n)=>`<div class="metric"><span>${label}</span><b>${n}</b></div>`;
function draw(){
 const g=studies[study.value][pick.value],a=g["663C"],b=g["674"];
 by("sample").textContent=num(b.familias)+" familias · "+num(b.llegadas)+" recuperaciones hasta 8 s";
 const bar=(name,r,style)=>`<div class="row"><b>${name}</b><span>${num(r.mae,5)} s</span></div><div class="track" aria-hidden="true"><i class="fill ${style}" style="width:${100*r.mae/Math.max(a.mae,b.mae)}%"></i></div>`;
 const both=(name,field,den)=>row(name,count(a[field],a[den]),count(b[field],b[den]));
 const delta=b.cambioMAE;
 by("result").innerHTML=`<div class="summary">
 ${head("Aciertos de 674",num(b.aciertos),num(b.ganados)+(b.ganados===1?" ganado · ":" ganados · ")+num(b.perdidos)+(b.perdidos===1?" perdido":" perdidos"))}
 ${head("Cobertura de 674",pct(b.cobertura),num(b.cifras)+" de "+num(b.llegadas)+" con cifra")}
 ${head("Cambio en error medio",change(delta),delta>0?"Mayor error que 663C":delta<0?"Menor error que 663C":"Sin cambio")}
 </div><div class="cards"><article><h2>Error absoluto medio</h2><p class="note">Solo en recuperaciones con cifra. Una barra más corta indica menor error.</p>
 ${bar("663C",a,"")}${bar("674",b,"new")}
 <p class="caption">El cambio medio fue de <b class="${tone(-delta)}">${change(delta)}</b>. El intervalo del 95 % por remuestreo familiar va de ${change(b.p025)} a ${change(b.p975)}.${b.p025<=0&&b.p975>=0?" Incluye el cero.":""}</p></article>
 <article><h2>Alarmas en 674</h2>${b.controles&&b.tardias?
 metric("Falsos positivos",count(b.fp,b.controles))+metric("Falsos positivos nuevos",num(b.fpNuevos))+metric("Anticipaciones",count(b.anticipadas,b.tardias))+metric("Anticipaciones nuevas",num(b.anticipadasNuevas))+
 '<p class="caption">Un falso positivo asigna un tiempo a un control sin cruce. Una anticipación fecha antes del límite una recuperación que llega después.</p>':
 '<p>Este grupo solo incluye recuperaciones hasta 8 s. No contiene controles ni casos tardíos. Selecciona «Todas las tomas» para revisar las alarmas.</p>'}</article></div>
 <section><h2>Resultado de cada modelo</h2><p class="note">Un acierto exige un error absoluto menor de 0,5 s respecto del primer cruce del 90 % desde la retirada.</p>
 <table><thead><tr><th>Medida</th><th>663C</th><th>674</th></tr></thead><tbody>
 ${row("Cobertura",pct(a.cobertura),pct(b.cobertura))}
 ${row("Sin cifra",num(a.llegadas-a.cifras),num(b.llegadas-b.cifras))}
 ${row("Aciertos",num(a.aciertos),num(b.aciertos))}
 ${row("Errores de 0,5 s o más",num(a.errores),num(b.errores))}
 ${b.lentas?both("Aciertos de 6 a 8 s","aciertosLentos","lentas"):""}
 ${b.desde75?both("Aciertos de 7,5 a 8 s","aciertosDesde75","desde75"):""}
 ${b.controles?row("Falsos positivos",num(a.fp),num(b.fp)):""}
 ${b.tardias?row("Anticipaciones",num(a.anticipadas),num(b.anticipadas)):""}
 </tbody></table><p class="caption">Los aciertos por duración se comparan con todas las recuperaciones del tramo, incluidas las que quedaron sin cifra.</p></section>`;
 for(const r of by("groups").rows)r.setAttribute("aria-current",r.dataset.id===pick.value?"true":"false");
}
for(const [id,g] of Object.entries(studies.Conjunto))pick.add(new Option(g.name,id));
function switchStudy(){
 by("file").textContent=study.value+"674.csv";
 by("groups").replaceChildren();
 for(const [id,g] of Object.entries(studies[study.value])){
 const r=by("groups").insertRow(),d=g["674"].cambioMAE,n=g["674"].aciertos-g["663C"].aciertos;
 r.dataset.id=id;
 r.innerHTML=`<th scope="row"><button type="button">${g.name}</button></th><td class="${tone(n)}">${signed(n)}</td><td class="${tone(-d)}">${change(d)}</td>`;
 r.querySelector("button").onclick=()=>{pick.value=id;draw();pick.focus({preventScroll:true});window.scrollTo(0,0)};
}
 draw();
}
pick.onchange=draw;study.onchange=switchStudy;switchStudy();
</script></body></html>
"""


if __name__ == "__main__":
    (HERE / "Capilar674.html").write_text(
        PAGE.replace("__DATA__", data()), encoding="utf-8"
    )

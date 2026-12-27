"""Panel autónomo con ejemplos RGB simulados seleccionados por error geométrico."""

from base64 import b64encode
from hashlib import sha256
import json

import cv2 as cv
import numpy as np

from auditar480 import read, rows
from contacto474 import decode
from lote480 import HERE, WORK


def jpg(frame):
    ok, buf = cv.imencode(".jpg", frame, [cv.IMWRITE_JPEG_QUALITY, 92])
    assert ok
    return "data:image/jpeg;base64," + b64encode(buf).decode("ascii")


def examples():
    records = rows(484, "examen") + rows(484, "replica")
    examples = [
        r
        for r in records
        if r["case"] == "llega" and r["crf"] == 0 and r["applied"] and "projected" in r
    ]
    ordered = sorted(
        examples, key=lambda r: r["prior"]["error"] - r["recentered"]["error"]
    )
    controls = [
        r
        for r in records
        if r["case"] == "nula"
        and r["crf"] == 0
        and r["proposal"].get("other")
        and r["direct"]
        and not r["applied"]
    ]
    return [
        (ordered[len(ordered) // 2], "Cambio mediano"),
        (ordered[-1], "Mayor mejora"),
        (ordered[0], "Mayor retroceso"),
        (max(controls, key=lambda r: r["proposal"]["error"]), "Otro dedo"),
    ]


def build(row, label):
    k = row["key"]
    folder = WORK / "banco"
    tag = row["tag"]
    a = read(WORK / f"trayectoria484{tag}.json")[k]
    prior = read(WORK / f"superficie484{tag}.json")[k]["center"]["anchor"]
    with np.load(folder / "fotos" / (k + ".npz")) as f:
        start = float(np.float32(f["start"]))
        path = folder / "clips" / (k + ".mp4")
        assert f["sha"].item() == sha256(path.read_bytes()).hexdigest()
    rest, frames = decode(path, start)
    with np.load(WORK / f"verdad480/{row['seed']}.npz") as z:
        truth = z["atlas"][0].tolist()
        current = z["trajectory"][0, 13].tolist() if row["case"] == "llega" else None
    indices = [a["times"].index(t) for t in (-0.16, 0.5)]
    points = [a["trajectory"][j] if a["registered"][j] else None for j in indices]
    return dict(
        title=label,
        seed=row["seed"],
        tag=tag,
        prior=prior,
        goal=truth,
        proposal=a["anchor"],
        applied=a["anchor"] if row["applied"] else prior,
        old=row["prior"]["error"],
        new=row["recentered"]["error"],
        trial=row["proposal"]["error"],
        used=row["applied"],
        point=points,
        post=current,
        images=[jpg(rest)] + [jpg(frames[j]) for j in indices],
        glove=row["glove"],
        motion=bool(row["motion"]),
        neighbor=bool(row["neighbor"]),
    )


PAGE = """<!doctype html>
<html lang="es">
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Capilar 480–481 · Seguimiento del pulpejo</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#eef4f3;color:#17334a;font:16px/1.48 system-ui,sans-serif}main{max-width:1040px;margin:24px auto;padding:0 18px}
header,nav,.legend,.top{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}header{font-size:.85rem;letter-spacing:.04em;color:#12655c}header strong{font-size:1.1rem}
h1{font-size:clamp(1.55rem,4vw,2.15rem);line-height:1.16;margin:.85em 0 .25em}p{margin:.6em 0}nav{justify-content:flex-start;margin:21px 0 12px;gap:7px}
button{background:white;border:1px solid #b6cbcb;padding:10px 14px;font:inherit;font-size:.92rem;font-weight:650;border-radius:10px;cursor:pointer;color:inherit}
button[aria-pressed=true]{background:#08675e;border-color:#08675e;color:white}button:focus-visible,input:focus-visible{outline:3px solid #bd6100;outline-offset:3px}
section{background:white;border:1px solid #cedddd;border-radius:18px;padding:clamp(12px,2vw,24px)}
h2{font-size:1.24rem;margin:0}label{font-size:.93rem;cursor:pointer}input{accent-color:#08675e}
#status,footer,.legend{color:#456276;font-size:.9rem}
.views{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
figure{margin:0;min-width:0}figcaption{font-size:.95rem;font-weight:650;margin-bottom:8px;text-align:center}
svg{display:block;background:#172f36;border-radius:10px;width:100%;aspect-ratio:144/161}svg *{vector-effect:non-scaling-stroke}
.legend{justify-content:flex-start;gap:5px 18px;margin:14px 0}
.legend b{display:inline-grid;place-items:center;background:#18323b;width:24px;height:24px;border-radius:6px;font:700 1.16rem/1 system-ui}
.metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:12px}
.metrics span{display:block;font-size:.87rem;color:#456276}.metrics strong{font-size:1.35rem}
.metrics div{background:#edf6f5;border-radius:10px;padding:10px 14px}
#explain{margin:14px 0 0 0}footer{margin:14px 0 30px}
@media(max-width:620px){.views{grid-template-columns:1fr 1fr;gap:8px}.views figure:first-child{grid-column:1/-1}.views figure:first-child svg{max-height:42vh}
.metrics{gap:4px}.metrics span{font-size:.75rem}.metrics strong{font-size:1.05rem}.metrics div{padding:8px}button{font-size:.84rem;padding:9px}figcaption{font-size:.84rem}}
</style>
<main>
<header><strong>Capilar 480–481</strong><span>Vídeos simulados · Solo investigación</span></header>
<h1>¿Seguimos el tejido que se comprimió?</h1>
<p>Elige una escena y compara dónde estimaba el centro Capilar 462 con la posición que conserva Capilar 481 después de comprobar la huella del contacto.</p>
<nav aria-label="Escenas"></nav>
<section>
<div class="top"><h2 id="case"></h2><label><input id="show" type="checkbox" checked> Mostrar marcas</label></div>
<p id="status"></p>
<div class="views">
<figure><figcaption>Reposo</figcaption><svg aria-label="Posición de los centros en reposo" viewBox="0 0 144 161"></svg></figure>
<figure><figcaption>Contacto · −0,16 s</figcaption><svg aria-label="Proyección durante la oclusión" viewBox="0 0 144 161"></svg></figure>
<figure><figcaption>Retirada · +0,50 s</figcaption><svg aria-label="Proyección tras descubrir el tejido" viewBox="0 0 144 161"></svg></figure>
</div>
<div class="legend">
<span><b style="color:white">+</b> Referencia simulada</span>
<span><b style="color:#ffcd68">□</b> Anterior · 462</span>
<span><b style="color:#63ffd6">○</b> Aplicado · 481</span>
<span><b style="color:#f9aaf4">◇</b> Propuesta · 480</span>
</div>
<strong>Error del centro en reposo</strong>
<div class="metrics"><div><span>Anterior</span><strong id="old"></strong></div><div><span>Propuesto</span><strong id="trial"></strong></div><div><span>Aplicado</span><strong id="new"></strong></div></div>
<p id="explain" aria-live="polite"></p>
</section>
<footer>El rombo rosa sigue la propuesta en cada imagen. Cuando el operador tapa el tejido, la posición se estima a partir del movimiento del entorno. Una marca ausente indica registro insuficiente o referencia no disponible. Las imágenes muestran los primeros 161 de 256 píxeles de altura. Los cálculos usan la imagen completa de 144 × 256.<br><br>Selección por diferencia de error entre centros en los vídeos RGB de examen y réplica con corrección y proyección disponibles. El último ejemplo muestra el mayor desvío rechazado hacia otro dedo entre controles nulos RGB que pasaron la comprobación inicial. Estos casos ilustran aciertos y fallos. No estiman la frecuencia de cada resultado.</footer>
</main>
<script>
const cases=__DATA__;
let current=0;
const by=id=>document.getElementById(id), fmt=x=>x.toFixed(2).replace(".",",")+" px";
function draw(p,type){
 if(!p||!by("show").checked)return "";
 let [x,y]=p;
 let [color,d]=({
 prior:["#ffcd68","M-5 -5H5V5H-5Z"],
 proposal:["#f9aaf4","M0 -9L9 0L0 9L-9 0Z"],
 applied:["#63ffd6","M-3.5 0a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0 -7 0"],
 goal:["white","M-2.7 0H2.7M0 -2.7V2.7"]})[type];
 return '<g transform="translate('+x+' '+y+')" fill="none"><path d="'+d+'" stroke="#02171d" stroke-width="3.3"/><path d="'+d+'" stroke="'+color+'" stroke-width="1.9"/></g>';
}
function select(i){
 current=i;
 const r=cases[i];
 document.querySelectorAll("nav button").forEach((b,j)=>b.setAttribute("aria-pressed",i===j));
 by("case").textContent=r.title+" · Mano "+r.seed;
 by("status").textContent=[r.tag==="examen"?"Examen":"Réplica",r.glove?"Con guante":"Sin guante",r.motion?"Con movimiento":"Sin movimiento añadido",r.neighbor?"Con señal en el vecino":null].filter(Boolean).join(" · ");
 let overlay=[draw(r.prior,"prior")+draw(r.proposal,"proposal")+draw(r.applied,"applied")+draw(r.goal,"goal"),draw(r.point[0],"proposal"),draw(r.point[1],"proposal")+draw(r.post,"goal")];
 document.querySelectorAll("svg").forEach((v,j)=>v.innerHTML='<image x="-.5" y="-.5" width="144" height="256" href="'+r.images[j]+'"/>'+overlay[j]);
 ["old","trial","new"].forEach(k=>by(k).textContent=fmt(r[k]));
 by("explain").textContent=r.used?
 (r.new<r.old?"El cambio acerca el centro al objetivo en ":"La corrección aleja el centro del objetivo en ")+fmt(Math.abs(r.old-r.new))+". La propuesta y el centro aplicado coinciden.":
 "El dedo objetivo no se blanqueó. La señal del vecino desvió la propuesta. La separación entre centros hizo que Capilar 481 mantuviera el centro anterior. Ninguna posición, por sí sola, demuestra que hubo recuperación.";
}
cases.forEach((r,i)=>{const b=document.createElement("button");b.textContent=r.title;b.onclick=()=>select(i);document.querySelector("nav").append(b)});
by("show").onchange=()=>select(current);
select(0);
</script></html>"""

if __name__ == "__main__":
    cv.setNumThreads(1)
    data = [build(r, label) for r, label in examples()]
    (HERE / "Trayectoria480.html").write_text(
        PAGE.replace("__DATA__", json.dumps(data, allow_nan=False)) + "\n"
    )

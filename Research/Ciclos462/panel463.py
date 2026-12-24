"""Visual local de los píxeles y trayectorias del contrafactual óptico."""

import base64
from pathlib import Path
import json
import cv2 as cv
import numpy as np
from limites463 import construct, report
from reposo463 import estimate

HERE = Path(__file__).resolve().parent


def frame(img):
    # Recorte idéntico del archivo BGR sintético, sin amplificar diferencias.
    ok, data = cv.imencode(".png", img[25:149, 31:114])
    if not ok:
        raise ValueError("PNG")
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


def main():
    cv.setNumThreads(1)
    assert report() == json.loads((HERE / "Limites463.json").read_text())
    data = {}
    full = construct()[0]["frames"]
    for key, paused, light in [
        ("fijo", True, "ninguna"),
        ("global", True, "global"),
        ("local", True, "local"),
        ("completo", False, "ninguna"),
    ]:
        s, y = construct(paused, light)
        frames = s["frames"]
        r = estimate(s)
        data[key] = dict(
            images=[frame(f) for f in frames],
            truth=y.tolist(),
            estimated=r["curve"],
            different=np.any(frames != full, axis=-1).sum((1, 2)).tolist(),
        )
    (HERE / "Identidad463.html").write_text(
        TEMPLATE.replace(
            "__OBS__", json.dumps(data, allow_nan=False, separators=(",", ":"))
        )
    )


TEMPLATE = """<!DOCTYPE html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Capilar 463 · La misma imagen, dos desenlaces</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f1f5f5;color:#183644;font:16px/1.46 system-ui,sans-serif}main{max-width:910px;margin:auto;padding:24px 17px}header,.scene,.range,.leg,.stats{display:flex;align-items:center;justify-content:space-between;gap:12px}header{font-size:14px;border-bottom:1px solid #c7d7dc;padding-bottom:14px}header b{color:#006b61}h1{margin:24px 0 9px;font-size:clamp(25px,4vw,37px);line-height:1.14;letter-spacing:-.7px}p{color:#415d69;margin:10px 0 16px}article{border:1px solid #d9e4e6;background:white;border-radius:16px;padding:clamp(12px,2vw,23px)}.cases{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:14px}button{font:600 15px system-ui;background:white;border:1px solid #9bb3b6;border-radius:9px;padding:10px 15px;cursor:pointer;color:#254653}button[aria-pressed=true]{color:white;background:#046e64;border-color:#046e64}.scene{align-items:stretch;gap:22px}.samples{display:flex;gap:8px;width:32%;min-width:204px}figure{margin:0;width:50%}img{width:100%;border-radius:10px;vertical-align:middle}figcaption{font-size:13px;text-align:center;margin-top:5px}.plot{min-width:0;flex:1}.leg{font-size:13px;justify-content:flex-start;gap:15px;flex-wrap:wrap}.leg b{color:#00756a}.leg span{color:#ab4b0e}.stats{margin-top:14px;align-items:stretch;gap:8px}.stat{padding:12px;background:#eef5f5;border-radius:9px;flex:1;font-size:14px}.stat b{display:block;font-size:clamp(17px,2.7vw,24px);font-variant-numeric:tabular-nums}.range{margin-top:14px}.range input{flex:1;accent-color:#00756a;min-width:30px}.range label{font-size:14px}.range output{min-width:47px;font-variant-numeric:tabular-nums}svg{display:block;width:100%}small{display:block;color:#526b75;margin-top:15px}#note{margin-bottom:0}button:focus-visible{outline:3px solid #cc7218;outline-offset:2px}@media(max-width:650px){.scene{display:block}.samples{margin:auto;width:50%;max-width:240px}.plot{margin-top:13px}.stats{gap:4px}.stat{font-size:12px;padding:8px 6px}.cases button{flex:1;font-size:14px;padding:8px 7px}.leg{gap:9px;font-size:12px}.range label{max-width:100px}}
</style>
<main><header><b>Capilar · 463</b><span>Ensayo óptico sintético</span></header>
<h1>La misma imagen, dos desenlaces</h1>
<p>En el primer dedo la recuperación continúa. En el segundo se detiene al 85 %. Cambia la iluminación del segundo dedo y observa qué percibe el lector.</p>
<div class="cases" role="group" aria-label="Iluminación del segundo dedo"><button data-case="fijo">Luz estable</button><button data-case="global">Cambio global</button><button data-case="local">Cambio local</button></div>
<article><div class="scene"><div class="samples"><figure><img id="full" alt="Simulación de recuperación completa"><figcaption>Continúa</figcaption></figure><figure><img id="partial" alt="Simulación de recuperación detenida"><figcaption>Se detiene</figcaption></figure></div>
<div class="plot"><div class="leg"><b>━ Déficit programado</b><span>┅ Estimación del lector</span></div>
<svg viewBox="0 0 460 184" role="img" aria-label="Déficit del segundo dedo a lo largo de los 19 instantes. La línea horizontal indica un déficit del 10 por ciento."></svg>
</div></div>
<div class="range"><label for="clock">Desde la retirada</label><input type="range" min="0" max="18" step="1" value="18" id="clock"><output for="clock"></output></div>
<div class="stats"><div class="stat">Píxeles distintos<b id="diff"></b></div><div class="stat">Déficit real<b id="truth"></b></div><div class="stat">Déficit estimado<b id="apparent"></b></div></div>
<p id="note" aria-live="polite"></p></article>
<small>Dos escenas matemáticas con una silueta idealizada. El déficit se normaliza a los 0,5 s. Se muestran 19 muestras separadas por 0,5 s e imágenes RGB de 8 bits recortadas sin realce. Las diferencias se cuentan en el cuadro completo de 144 × 256 píxeles. La simulación local se diseñó para producir una coincidencia exacta y no estima su frecuencia en pacientes.</small></main>
<script>
const trials=__OBS__,q=k=>document.querySelector(k),range=q('#clock'),buttons=document.querySelectorAll('button');
const notes={fijo:'La señal deja un déficit residual cercano al 15 %. Las dos imágenes se distinguen al final y el lector conserva la diferencia.',global:'La deriva cromática también afecta a la falange. El lector compara cuatro zonas y recupera el déficit que se ocultaba en el centro.',local:'El cambio cromático se limita a la huella comprimida. Las 19 imágenes coinciden píxel por píxel, aunque las trayectorias físicas difieren. La coincidencia entre referencias puede dar una falsa sensación de seguridad.'};
let mode='local';
function draw(){
const i=+range.value,s=trials[mode],pct=x=>(100*x).toFixed(1).replace('.',',')+' %',X=j=>45+j*22,Y=y=>150-128*y;
q('#full').src=trials.completo.images[i];q('#partial').src=s.images[i];
q('output').textContent=(.5+.5*i).toFixed(1).replace('.',',')+' s';q('#diff').textContent=s.different[i].toLocaleString('es-CL');
q('#truth').textContent=pct(s.truth[i]);q('#apparent').textContent=pct(s.estimated[i]);q('#note').textContent=notes[mode];
buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.case===mode)));
const points=v=>v.map((y,j)=>X(j)+','+Y(y)).join(' ');
let svg='<g font-family="system-ui" font-size="13" fill="#4f6d74">';
for(const v of [1,.5,.1])svg+='<text x="40" y="'+(Y(v)+4)+'" text-anchor="end">'+Math.round(100*v)+'%</text><path stroke="'+(v===.1?'#799ea2':'#dde7e6')+'" d="M45 '+Y(v)+'h396"/>';
for(const j of [0,5,10,15,18])svg+='<text x="'+X(j)+'" y="176" text-anchor="middle">'+String(.5+.5*j).replace('.',',')+' s</text>';
svg+='<path stroke="#889da2" d="M'+X(i)+' 14v142"/>';
for(const [series,color,dash] of [[s.truth,'#00756a',''],[s.estimated,'#b94e0a','5,5']]){
svg+='<polyline stroke="'+color+'" fill="none" stroke-width="3" stroke-dasharray="'+dash+'" points="'+points(series)+'"/><circle cx="'+X(i)+'" cy="'+Y(series[i])+'" r="4" fill="'+color+'"/>'}
q('svg').innerHTML=svg+'</g>';
}
range.oninput=draw;buttons.forEach(b=>b.onclick=()=>{mode=b.dataset.case;draw()});draw();
</script></html>
"""
if __name__ == "__main__":
    main()

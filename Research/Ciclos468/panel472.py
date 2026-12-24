"""Panel local autocontenido. Solo agregados de las simulaciones."""

from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
extra = json.loads((HERE / "Contraste472.json").read_text())
r = extra["primary"]
end = json.loads((HERE / "Verificacion472.json").read_text())

panels = {}


def add(label, stats, explanation):
    panels[label] = dict(
        data={
            m: {
                k: v[k]
                for k in [
                    "point",
                    "eligible",
                    "hit",
                    "fp",
                    "control",
                    "mae",
                    "wrong",
                    "files",
                ]
            }
            for m, v in stats.items()
            if m in ("448", "454", "460", "466", "466S", "472", "472T", "472R")
        },
        note=explanation,
    )


for title, group, detail in [
    (
        "Prueba principal",
        "total",
        "48 manos simuladas. Cada episodio se codificó en tres formatos. Se evalúa cada versión del lector sobre los mismos archivos.",
    ),
    (
        "De 6 a menos de 8 s",
        "total_lentos",
        "30 manos con recuperación lenta. Esta vista incluye únicamente episodios que alcanzaron el 90 %.",
    ),
    (
        "De 7 a menos de 8 s",
        "total_siete",
        "18 manos cerca de la frontera de 8 segundos. El denominador incluye las abstenciones.",
    ),
    (
        "RGB conservado",
        "crf0",
        "48 manos. Formato de simulación que conserva los valores originales de color.",
    ),
    (
        "Compresión moderada",
        "crf18",
        "48 manos. Videos H.264 con CRF 18, comparables con las otras dos versiones del mismo episodio.",
    ),
    (
        "Compresión fuerte",
        "crf28",
        "En cinco de 48 parejas los fotogramas seguían idénticos hasta medio segundo después del T90. Una pareja nunca se diferenció.",
    ),
    ("Examen", "tagexamen", "Primera partición de 24 manos nuevas."),
    (
        "Réplica",
        "tagreplica",
        "Segunda partición de 24 manos nuevas. Se mantiene la regla del examen.",
    ),
    (
        "Con guante",
        "gloveTrue",
        "32 manos simuladas. El operador comprime el pulpejo con un guante.",
    ),
    (
        "Con dedo vecino",
        "neighborTrue",
        "36 manos. La escena contiene uno o más dedos vecinos.",
    ),
    (
        "Guante y vecino",
        "guanteVecino",
        "27 manos con ambos desafíos en el mismo episodio.",
    ),
]:
    add(title, r[group], detail)
for title, g, group, note in [
    (
        "Ampliación de 16 manos",
        extra["extra"],
        "total",
        "Primera evaluación posterior a la revisión. Incluye 144 archivos y 96 controles.",
    ),
    (
        "Confirmación de 24 manos",
        end["final"],
        "total",
        "Segundo grupo tras la revisión, con 216 archivos. Se conservaron las mismas reglas.",
    ),
    (
        "Evaluación de 472R",
        end["prospective"],
        "total",
        "40 manos que no se usaron para diseñar 472R. Incluye las dos ampliaciones y 240 controles.",
    ),
    (
        "Lentos tras la revisión",
        end["prospective"],
        "total_lentos",
        "40 manos posteriores al diseño de 472R. Se incluyen aquí solo las recuperaciones de 6 a menos de 8 s.",
    ),
    (
        "Conjunto de 88 manos",
        end["all"],
        "total",
        "Resumen exploratorio de 792 archivos. Las primeras 48 manos orientaron la revisión de 472R.",
    ),
    (
        "Lentos en las 88 manos",
        end["all"],
        "total_lentos",
        "Resumen exploratorio de las recuperaciones de 6 a menos de 8 segundos. Las copias de la misma mano están relacionadas.",
    ),
]:
    add(title, g[group], note)
for c, label in [
    (0, "RGB conservado"),
    (18, "compresión moderada"),
    (28, "compresión fuerte"),
]:
    add(
        "Lentos · " + label,
        end["prospective"][f"crf{c}_lentos"],
        "25 recuperaciones lentas de las 40 manos posteriores al diseño de 472R. La misma mano se compara entre formatos.",
    )
(HERE / "Capilar472.html").write_text(
    """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Capilar 472 · Resultados</title>
<style>
*{box-sizing:border-box}body{background:#f3f6f5;color:#18343c;font:16px/1.5 system-ui;margin:0}main{max-width:940px;margin:0 auto;padding:30px 18px}header,.legend,.lead{display:flex;align-items:center;gap:15px;flex-wrap:wrap}header,.lead{justify-content:space-between}header{border-bottom:1px solid #cedada;padding-bottom:18px;font-size:14px}strong,a{color:#00685f}h1{font-size:clamp(26px,4vw,38px);line-height:1.12;letter-spacing:-1px;margin:30px 0 10px}p{max-width:80ch;color:#425f68}article{background:white;border:1px solid #d6e2df;border-radius:16px;padding:clamp(12px,3vw,28px);margin:18px 0}select{border:1px solid #91aba8;border-radius:8px;padding:10px;background:#fff;color:inherit;font:inherit;max-width:100%}.legend,small,footer{font-size:14px;color:#425f68}.legend span:before{content:'';display:inline-block;width:12px;height:12px;background:#00776d;margin-right:6px;border-radius:3px}.legend span+span:before{background:#a8cbc7}.row{display:grid;grid-template-columns:52px auto 68px;gap:12px;align-items:center;margin:16px 0}.rail{display:flex;height:21px;border-radius:5px;background:#eef2f3;overflow:hidden}.rail b{background:#00776d}.rail i{background:#a8cbc7}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:clamp(12px,2vw,15px)}td,th{padding:12px 3px;text-align:right;border-bottom:1px solid #dee8e6}td:first-child,th:first-child{text-align:left}th{font-weight:600}tr.focus{background:#e9f6f2}h2{font-size:19px;margin:0}.legend{margin-top:22px}#note{min-height:3em}footer{padding-bottom:20px}a{font-weight:600}small{display:block;margin-top:14px}
</style><main><header><strong>Capilar · 468–472</strong><span>Laboratorio de simulación</span></header>
<h1>¿Cuándo acierta el lector?</h1><p>Un acierto exige menos de medio segundo de error respecto al T90 simulado. Las barras incluyen todas las recuperaciones completas de menos de 8 segundos, incluso cuando el lector se abstuvo.</p>
<article><div class="lead"><h2>Mediciones por versión</h2><select aria-label="Muestra de evaluación"></select></div>
<p id="note" aria-live="polite"></p><div class="legend"><span>Error &lt; 0,5 s</span><span>Otras cifras</span></div><div id="bars" aria-hidden="true"></div>
<table><thead><tr><th>Versión</th><th>Cifras</th><th>Aciertos</th><th>MAE</th><th>FP</th><th>Lado<br>erróneo</th></tr></thead><tbody></tbody></table>
<small>466S conserva los tiempos previos. 472T desactiva las nuevas lecturas. 472R exige corroboración de la trayectoria antes de ampliarlas. Se diseñó tras ver las primeras 48 manos. El error absoluto medio (MAE) se calcula entre las cifras evaluables. FP cuenta salidas en controles o antes del cruce. El lado erróneo indica una confusión entre menos de 8 s y al menos 8 s.</small></article>
<article><h2>¿Qué ven las distintas zonas?</h2><p>Explora tres manos simuladas del banco anterior. Observa cómo cambia la lectura cuando una región recupera el color antes que sus vecinas o cuando la compresión del video oculta las diferencias.</p><a href="Relojes469.html">Abrir el visor de regiones →</a></article>
<footer>Resultados experimentales en videos sintéticos. Sin validación clínica.</footer></main>
<script>
const sets=DATA,sel=document.querySelector('select'),fmt=n=>n.toFixed(3).replace('.',',');
for(const name of Object.keys(sets))sel.add(new Option(name,name));
function paint(){const {data,note}=sets[sel.value];document.querySelector('#note').textContent=note;const tb=document.querySelector('tbody'),bars=document.querySelector('#bars');tb.replaceChildren();bars.replaceChildren();
for(const [v,s] of Object.entries(data).sort(([a],[b])=>a.localeCompare(b))){
const tr=tb.insertRow();if(v==='472R')tr.className='focus';
for(const t of [v,s.point+'/'+s.eligible,s.hit+'/'+s.eligible,s.mae==null?'—':fmt(s.mae)+' s',s.control?s.fp+'/'+s.control:'—',s.wrong])tr.insertCell().textContent=t;
const row=document.createElement('div');row.className='row';row.innerHTML='<b>'+v+'</b><div class="rail"><b style="width:'+100*s.hit/s.eligible+'%"></b><i style="width:'+100*(s.point-s.hit)/s.eligible+'%"></i></div><span>'+s.hit+' / '+s.eligible+'</span>';bars.append(row)}}
sel.value='Evaluación de 472R';sel.onchange=paint;paint()</script></html>
""".replace("DATA", json.dumps(panels, ensure_ascii=False))
)

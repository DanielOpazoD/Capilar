"""Añadir la confirmación sin alterar el análisis inicial del panel."""

import json
from pathlib import Path

root = Path(__file__).resolve().parent
source = root.parent / "Panel.html"
base = source.read_text()
a = json.loads((root / "Confirmacion.json").read_text())
c = json.loads((root / "ConcordanciaNueva.json").read_text())


def table(k):
    rows = ""
    for l in ("79", "80", "80B", "80C"):
        r = (c if l == "80C" else a)[k][l]
        err = ("%.3f" % r["mae"]).replace(".", ",")
        rows += f"""<tr><td>Capilar {l}</td><td>{r["valid"]} / {r["crossings"]}</td><td>{r["hit"]} / {r["valid"]}</td><td>{err} s</td><td>{a["total"][l]["fp"] if l != "80C" else c["total"][l]["fp"]}</td></tr>"""
    return (
        '<div class="scroll"><table><thead><tr><th>Lector</th><th>Medidos / cruces</th><th>Aciertos / medidos</th><th>Error medio</th><th>Falsos</th></tr></thead><tbody>'
        + rows
        + "</tbody></table></div>"
    )


section = (
    """<section id="confirmacion"><div class="row"><h2>Segunda prueba · 100 manos distintas</h2><span class="pill">600 videos nuevos</span></div>
<p>80B permite nuevas mediciones solo en rellenos lentos. 80C exige además que las dos reglas coincidan. Los filtros de arriba solo afectan a la primera prueba.</p>
<div class="tools"><button id="global" aria-pressed="true">Todos los cruces</button><button id="long" aria-pressed="false">Desde 6 s</button></div>
<div id="general">"""
    + table("total")
    + """</div><div id="late" hidden>"""
    + table("slow")
    + """</div>
<p class="notes">Se conservan los 400 controles al cambiar la duración. 80B agregó dos tiempos, uno con error de 0,508 s. 80C redujo el error medio en las mismas nueve mediciones. Es un análisis secundario. Ninguna variante superó todos los criterios.</p>
<script>for(const name of ['global','long'])document.getElementById(name).onclick=()=>{document.getElementById('general').hidden=name==='long';document.getElementById('late').hidden=name==='global';for(const key of ['global','long'])document.getElementById(key).setAttribute('aria-pressed',name===key)}</script></section>"""
)
if 'id="confirmacion"' not in base:
    source.write_text(
        base.replace(
            '<section><div class="row"><h2>¿Cambia',
            section + '<section><div class="row"><h2>¿Cambia',
        ).replace(
            "Lectura de los videos originales", "Primera prueba · 600 videos originales"
        )
    )

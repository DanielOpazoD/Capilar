"""Visor de 658–659, sin consultar señales ni predicciones individuales.

Desde Research/Ciclos653, ejecutar python3 -B visor658.py
Admite --directorio CARPETA y --salida ARCHIVO.html y solo requiere Python.
"""

import argparse
import copy
import json
import sys
from pathlib import Path

from evaluar658 import BASE, PREVIOUS, swap_models, swap_report

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos653"
LEGACY = HERE.parent / "Ciclos644"


def _aggregate(report):
    sys.path.insert(0, str(LEGACY))
    try:
        from visor649 import prepare as previous
    finally:
        sys.path.pop(0)
    return previous(swap_report(copy.deepcopy(report)))


def _verify(stats, baseline, views):
    """Contrastar las familias únicas con los tres recuentos de exposiciones."""
    n = stats["n"]
    if any(v < 0 for v in stats.values()) or any(t["n"] != n for t in views):
        raise ValueError("Denominador de familias inválido")
    for count, metric, camera in (
        ("Cifra", "tomasConCifra", "cifras"),
        ("Acierto", "tomasConAcierto", "estricto"),
    ):
        one = stats["con" + count]
        two = stats[count.lower() + "EnDosOMas"]
        three = stats[count.lower() + "EnTres"]
        if (
            not three <= two <= one <= n
            or one + two + three != stats[metric]
            or stats[metric] != sum(v[camera] for v in views)
            or one - baseline["con" + count]
            != stats["ganan" + count] - stats["pierden" + count]
        ):
            raise ValueError("Familias y exposiciones incompatibles")
    rescued = stats["recuperadasConAcierto"]
    if (
        stats["sinCifraAntes"] != n - baseline["conCifra"]
        or rescued + stats["nuevasSinAcierto"] != stats["gananCifra"]
        or stats["gananCifra"] > stats["sinCifraAntes"]
        or rescued > stats["gananAcierto"]
        or stats["recuperadasConTresAciertos"] + stats["recuperadasConErrorTambien"]
        > rescued
    ):
        raise ValueError("Recuento incompatible de familias recuperadas")


def prepare(report):
    d = report["decision"]
    if next(iter(d["balance"])) != BASE:
        raise ValueError("La referencia debe ser 648S")
    data = _aggregate(report)
    data["decision"] = d
    data["orden"] = [PREVIOUS if name == BASE else name for name in data["orden"]]
    data["familias"] = families = report["familias"]
    if families["total"]["general"]["todas"] != d["familiasGeneral"]:
        raise ValueError("Resumen general incoherente")
    for rep, by_origin in data["views"].items():
        for origin, by_camera in by_origin.items():
            for camera, models in by_camera.items():
                by_camera[camera] = swap_models(models)
            for segment in by_camera["base"][BASE]["tramos"]:
                group = families[rep][origin][segment]
                for reader in d["balance"]:
                    views = [
                        models[reader]["tramos"][segment]
                        for models in by_camera.values()
                    ]
                    _verify(group[reader], group[BASE], views)
    return data


def read_stages(work):
    first = json.loads((work / "Resultados658.json").read_bytes())
    data = prepare(first)
    path = work / "Resultados659.json"
    if path.exists():
        second = json.loads(path.read_bytes())
        if set(first["replicas"]) & set(second["replicas"]):
            raise ValueError("La confirmación repite réplicas de selección")
        if not set(second["decision"]["balance"]) <= set(first["decision"]["balance"]):
            raise ValueError("Lector desconocido en la confirmación")
        data["confirmation"] = prepare(second)
        data["adopted"] = adopted = second.get("adopcion")
        if adopted is not None:
            if (
                adopted.get("orden658", data["orden"]) != data["orden"]
                or adopted.get("elegido658", data["decision"]["lector"])
                != data["decision"]["lector"]
            ):
                raise ValueError("La confirmación no coincide con la selección")
            name = adopted["lector"]
            if name != BASE and (
                name not in data["orden"] or name not in data["confirmation"]["orden"]
            ):
                raise ValueError("El lector adoptado no superó ambas etapas")
    return data


FAMILY_SUMMARY = """
<div id="rescue" aria-live="polite">
 <div><small>Familias antes sin cifra que ahora tienen algún acierto</small>
 <strong id="recovered"></strong><p id="unread"></p></div>
 <div><b id="unique"></b><p id="uniqueNote"></p></div>
</div>"""

FAMILY_DETAIL = """
<div id="distinct">
 <h2 id="distinctTitle"></h2>
 <p id="distinctNote"></p>
 <div id="familyTable"></div>
 <p id="familyChange"></p>
 <p id="familyErrors"></p>
</div>"""

FAMILY_CSS = """
#rescue{display:grid;grid-template-columns:1fr 1fr;gap:13px;padding:14px 0 2px;align-items:center}
#rescue>div{border-left:3px solid var(--line);padding-left:13px}
#rescue>div:first-child{border-color:var(--teal)}
#recovered{display:block;font-size:27px;color:var(--teal);letter-spacing:-.7px;margin:2px 0}
#rescue p,#distinct p{font-size:13px;margin:4px 0}
#distinct{border-bottom:1px solid var(--line);padding-bottom:14px;margin-bottom:20px}
#distinct h2{font-size:18px}
#familyErrors{background:#f0f5f6;border-radius:9px;padding:10px}
@media(max-width:650px){#rescue{grid-template-columns:1fr}#recovered{font-size:23px}}
"""

FAMILY_JS = """
function showFamilies(m,r){
 const main=D.familiasGeneral[m],old=D.familiasGeneral[base];
 const rescued=main.recuperadasConAcierto,missed=main.sinCifraAntes;
 txt("recovered",missed?fmt(rescued)+" de "+fmt(missed)+" · "+pc(rescued,missed):"Sin familias pendientes");
 txt("unread","648S se abstuvo en las tres tomas de estas "+fmt(missed)+" familias. El candidato dio alguna cifra sin ningún acierto en "+fmt(main.nuevasSinAcierto)+".");
 txt("unique","Familias con cifra · "+fmt(old.conCifra)+" → "+fmt(main.conCifra)+" de "+fmt(main.n));
 txt("uniqueNote","De las "+fmt(rescued)+" recuperadas con acierto, "+fmt(main.recuperadasConTresAciertos)+" acertaron en las tres cámaras y "+fmt(main.recuperadasConErrorTambien)+" también tuvieron una cifra errónea.");
 const selected=page.familias[id("rep").value][id("origin").value][r];
 const a=selected[base], b=selected[m];
 txt("distinctTitle","Familias únicas · "+fmt(b.n));
 txt("distinctNote","Cada familia aporta una llegada vista bajo tres condiciones. Aquí se cuenta una sola vez. Una medición aislada podría obtener otro resultado.");
 table("familyTable",m,[
   ["Cifra en alguna cámara",a.conCifra,b.conCifra,"rate",b.n],
   ["Acierto en alguna cámara",a.conAcierto,b.conAcierto,"rate",b.n],
   ["Acierto en dos o más",a.aciertoEnDosOMas,b.aciertoEnDosOMas,"rate",b.n],
   ["Acierto en las tres",a.aciertoEnTres,b.aciertoEnTres,"rate",b.n]
 ]);
 txt("familyChange","Familias con cifra · "+fmt(b.gananCifra)+" ganadas y "+fmt(b.pierdenCifra)+" perdidas. Con acierto · "+fmt(b.gananAcierto)+" ganadas y "+fmt(b.pierdenAcierto)+" perdidas.");
 txt("familyErrors",b.sinCifraAntes?"De "+fmt(b.sinCifraAntes)+" familias sin cifra previa, "+fmt(b.recuperadasConAcierto)+" tienen ahora al menos un acierto y "+fmt(b.nuevasSinAcierto)+" solo tienen cifras erróneas. Entre las que ganan algún acierto, "+fmt(b.recuperadasConErrorTambien)+" tienen además un error en otra exposición.":"En este grupo no hay familias sin cifra previa.");
}
"""


def _template():
    """El panel de 649 proporciona los filtros, las tablas y las reglas comunes."""
    page = (LEGACY / "panel649.html.in").read_text(encoding="utf-8")
    page = (
        page.replace(PREVIOUS, BASE)
        .replace("{{INICIO}}", "658")
        .replace("{{FIN}}", "659")
    )
    page = page.replace("{{VETO_PREVIO}}", 'vetoPrevio:"veto de una etapa anterior",')
    for anchor, insert in (
        ("</style>", FAMILY_CSS),
        ('<div class="pulse" id="highlights"', FAMILY_SUMMARY),
        ('<div class="line"><h2>Aciertos', FAMILY_DETAIL),
        ("function draw(){", FAMILY_JS),
        ("decision(m);summary(m);", "showFamilies(m,r);"),
    ):
        if page.count(anchor) != 1:
            raise ValueError("Cambió la plantilla de comparación")
        page = page.replace(anchor, insert + anchor)
    return page.replace("\n \n", "\n\n")


def render(work=WORK, dest=None):
    root = Path(work)
    data = read_stages(root)
    filename = "Capilar659.html" if "confirmation" in data else "Capilar658.html"
    result = Path(dest) if dest is not None else root / filename
    if result.suffix.lower() != ".html" or result.is_symlink():
        raise ValueError("Elegir una salida HTML")
    payload = json.dumps(data, allow_nan=False, separators=(",", ":"))
    page = _template()
    if page.count("/*DATOS*/") != 1:
        raise ValueError("Marcador de datos inválido")
    result.write_text(
        page.replace("/*DATOS*/", payload.replace("<", r"\u003c")), encoding="utf-8"
    )
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directorio", type=Path, default=WORK)
    cli.add_argument("--salida", type=Path)
    args = cli.parse_args()
    print(render(args.directorio, args.salida))

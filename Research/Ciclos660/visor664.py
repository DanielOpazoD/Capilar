"""Panel interactivo local de 664 y 665. Solo requiere Python y los informes."""

import argparse
import copy
import json
import sys
from pathlib import Path

from evaluar664 import BASE, PREVIOUS, _alias, swap_models, swap_report

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos660"
sys.path.insert(0, str(HERE.parent / "Ciclos653"))
try:
    from visor658 import _template as previous_template
    from visor658 import prepare as previous
finally:
    sys.path.pop(0)


def _validate_causes(report):
    counts = report["causas"]
    if set(counts) != {"total", *report["replicas"]}:
        raise ValueError("Falta una réplica en el detalle de alarmas")
    for origin, cameras in counts["total"].items():
        for camera, readers in cameras.items():
            for name, causes in readers.items():
                for cause, counter in causes.items():
                    pieces = [
                        counts[r][origin][camera][name].get(cause, {})
                        for r in report["replicas"]
                        if origin in counts[r]
                    ]
                    if any(
                        v != sum(row.get(k, 0) for row in pieces)
                        for k, v in counter.items()
                    ):
                        raise ValueError(
                            "Los totales por causa no concuerdan con las réplicas"
                        )


def prepare(report):
    if next(iter(report["decision"]["balance"])) != BASE:
        raise ValueError("Se esperaba la referencia 657P")
    _validate_causes(report)
    legacy = copy.deepcopy({k: v for k, v in report.items() if k != "causas"})
    data = previous(swap_report(legacy))
    data["decision"] = report["decision"]
    data["orden"] = [_alias(k) for k in data["orden"]]
    data["familias"] = report["familias"]
    data["causas"] = report["causas"]
    for rep, origins in data["views"].items():
        for origin, cameras in origins.items():
            for camera, models in cameras.items():
                cameras[camera] = swap_models(models)
                for name, summary in cameras[camera].items():
                    causes = data["causas"][rep][origin][camera][name]
                    if (
                        sum(
                            k["actuales"] for c, k in causes.items() if c != "pendiente"
                        )
                        != summary["fp"]
                    ):
                        raise ValueError(
                            "Los recuentos por causa discrepan de los controles"
                        )
    return data


def read_stages(work):
    first = json.loads((work / "Resultados664.json").read_bytes())
    data = prepare(first)
    path = work / "Resultados665.json"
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
                adopted.get("orden664", data["orden"]) != data["orden"]
                or adopted.get("elegido664", data["decision"]["lector"])
                != data["decision"]["lector"]
            ):
                raise ValueError("La confirmación no coincide con la selección")
            survivors = [m for m in data["orden"] if m in data["confirmation"]["orden"]]
            chosen = next(iter(survivors), BASE)
            if (
                adopted["lector"] != chosen
                or adopted.get("actual", chosen) != chosen
                or adopted.get("superanAmbos", survivors) != survivors
            ):
                raise ValueError("La adopción cambia el orden de preferencia")
    return data


DETAIL = """
<div id="causes">
 <h3 id="causeHeading">Alarmas por causa</h3>
 <p id="causeScope"></p>
 <div id="causeTable"></div>
 <p id="mixed"></p>
 <p id="uniqueMixed"></p>
</div>
"""

STYLE = """
#causes{border-top:1px solid var(--line);margin-top:18px;padding-top:16px}
#causes p{font-size:13px}
#uniqueMixed{background:#f0f5f6;border-radius:9px;padding:10px}
#causes th,#causes td{overflow-wrap:anywhere}
#causes small{white-space:normal;display:block;font-size:12px;color:var(--muted)}
#causes table{table-layout:fixed}
#causes th:first-child{width:36%}
#causes th:last-child{width:28%}
"""

SCRIPT = """
function showCauses(m){
 const section=page.causas[id("rep").value][id("origin").value];
 const local=section[active][m], grouped=section.juntas[m];
 const labels={detenida:"Detención",mixta:"Parcial con luz",giro:"Giro",reflejo:"Reflejo",sombra:"Sombra",extendida:"Luz extendida",copia:"Copia óptica",pendiente:"Pendiente a 8 s"};
 const codes=Object.keys(local).sort((a,b)=>Number(a==="pendiente")-Number(b==="pendiente") || local[b].actuales-local[a].actuales);
 const selected=cameras.find(c=>c.dataset.scene===active).querySelector("b").textContent;
 txt("causeHeading","Alarmas por causa · "+selected);
 txt("causeScope","Todas las duraciones. La última fila cuenta anticipaciones. Las demás cuentan falsos positivos en controles sin T90.");
 table("causeTable",m,codes.map(k=>[label(k,labels),local[k].previas,local[k].actuales,"alarm"]));
 const rows=id("causeTable").querySelectorAll("tbody tr");
 rows.forEach((row,i)=>{
   const d=local[codes[i]];
   row.firstChild.append(node("small",fmt(d.tomas)+" tomas"));
   row.lastChild.append(node("small",fmt(d.nuevas)+" nuevas · "+fmt(d.evitadas)+" evitadas"));
   if(d.nuevas) row.lastChild.className="warn";
 });
 const a=local.mixta,b=grouped.mixta;
 txt("mixed",a?"En "+fmt(a.separadas)+" de "+fmt(a.tomas)+" pares, el lector acertó la llegada y se abstuvo en la recuperación parcial con luz. Dio una cifra en ambas escenas de "+fmt(a.ambasConCifra)+" pares, con menos de 0,5 s entre las cifras en "+fmt(a.ambasCercanas)+".":"Sin controles de recuperación parcial en este grupo.");
 txt("uniqueMixed",b?"En las tres cámaras juntas, "+fmt(b.familiasConAlarma)+" de "+fmt(b.familias)+" familias tuvieron alguna falsa alarma por recuperación parcial con luz. "+fmt(b.familiasConAlarmaNueva)+" familias tuvieron una alarma de este tipo en alguna toma en que 657P se abstuvo.":"");
 id("uniqueMixed").hidden=!b;
}
"""


def _template():
    template = (
        previous_template()
        .replace(PREVIOUS, BASE)
        .replace("658", "664")
        .replace("659", "665")
    )
    for key, insert in [
        ("</style>", STYLE),
        ('<div id="all">', DETAIL),
        ("function draw(){", SCRIPT),
        ('table("controls",m,alarms(a,b));', "showCauses(m);"),
    ]:
        if template.count(key) != 1:
            raise ValueError("Cambió la plantilla anterior")
        template = template.replace(key, insert + key)
    return template.replace("\n \n", "\n\n")


def render(work=WORK, dest=None):
    root = Path(work)
    data = read_stages(root)
    filename = "Capilar665.html" if "confirmation" in data else "Capilar664.html"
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

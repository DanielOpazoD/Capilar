"""Generar el panel local de Capilar sin cargar predicciones por toma.

Desde Research/Ciclos630, ejecutar una de estas órdenes
    python3 -B visor635.py              (selección y confirmación 635)
    python3 -B visor635.py --ciclo 636  (solo el ensayo 636)
Para otra carpeta de resultados usar --directorio y, opcionalmente, --salida.
Los filtros no participan en la selección del lector.
"""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos630"
BASE = "629"
SCENES = ("base", "tono", "deriva")
BINS = ("todas", "rapidas", "medias", "lentas", "limite")
COUNTS = (
    "familias",
    "controles",
    "fp",
    "fpNuevo",
    "fpEvitado",
    "tardios",
    "anticipa",
    "anticipaNueva",
    "anticipaEvitada",
)


def combine(cells):
    """Solo sumar réplicas independientes. Las cámaras comparten casos."""
    out = {key: sum(c[key] for c in cells) for key in COUNTS}
    out["tramos"] = {}
    for segment in BINS:
        rows = [c["tramos"][segment] for c in cells]
        t = {
            k: sum(r[k] for r in rows)
            for k in ("n", "cifras", "estricto", "comun", "ganadas", "perdidas")
        }
        for k in ("mae", "maeComun", "maeComun629"):
            count = "cifras" if k == "mae" else "comun"
            t[k] = (
                sum(r[k] * r[count] for r in rows if r[count]) / t[count]
                if t[count]
                else None
            )
        out["tramos"][segment] = t
    return out


def check(models):
    b = models[BASE]
    for m in models.values():
        if any(m[k] != b[k] for k in ("controles", "tardios", "familias")):
            raise ValueError("Los lectores no comparten los denominadores")
        for key, added, removed in (
            ("fp", "fpNuevo", "fpEvitado"),
            ("anticipa", "anticipaNueva", "anticipaEvitada"),
        ):
            if m[key] - b[key] != m[added] - m[removed]:
                raise ValueError("Recuento incoherente de nuevas alarmas")
        for k, t in m["tramos"].items():
            other = b["tramos"][k]
            if (
                not 0 <= t["estricto"] <= t["cifras"] <= t["n"]
                or t["n"] != other["n"]
                or t["comun"] + t["ganadas"] != t["cifras"]
                or t["comun"] + t["perdidas"] != other["cifras"]
            ):
                raise ValueError("Recuento de mediciones incoherente")


def prepare(report):
    decision, replicas = report["decision"], report["replicas"]
    names = set(decision["balance"])
    winner = decision["lector"]
    if (
        not replicas
        or BASE not in names
        or winner not in names
        or set(decision["elegibles"]) != names
        or not decision["elegibles"][winner]
    ):
        raise ValueError("La decisión no corresponde a los lectores del ensayo")
    origins = sorted(next(iter(replicas.values()))["base"]["origen"])
    if "total" in origins or "total" in replicas:
        raise ValueError("Nombre reservado para la agrupación")
    for banks in replicas.values():
        if set(banks) != set(SCENES):
            raise ValueError("Faltan exposiciones")
        for bank in banks.values():
            if set(bank["origen"]) != set(origins):
                raise ValueError("Faltan orígenes")
            for models in (bank["modelos"], *bank["origen"].values()):
                if set(models) != names:
                    raise ValueError("Faltan lectores")
                check(models)

    views = {}
    groups = {r: [r] for r in replicas}
    if len(replicas) > 1:
        groups = {"total": list(replicas), **groups}
    for rep, keys in groups.items():
        by_origin = views[rep] = {}
        for origin in ["total", *origins]:
            paired = by_origin[origin] = {}
            for camera in SCENES:
                raw = [replicas[r][camera] for r in keys]
                pool = [
                    c["modelos"] if origin == "total" else c["origen"][origin]
                    for c in raw
                ]
                paired[camera] = {
                    k: combine([p[k] for p in pool]) for k in decision["balance"]
                }
            for k in BINS:
                if len({m[BASE]["tramos"][k]["n"] for m in paired.values()}) != 1:
                    raise ValueError("Las exposiciones no comparten recuperaciones")
    return {"decision": decision, "views": views, "samples": report["remuestreos"]}


def read_stages(root, cycle):
    selection = json.loads((root / f"Resultados{cycle}.json").read_bytes())
    stages = {"seleccion": prepare(selection)}
    if cycle == 635:
        # Nunca presentar la selección preliminar como la decisión de 635.
        confirmation = json.loads(
            (root / "ResultadosConfirmacion635.json").read_bytes()
        )
        stages["confirmacion"] = prepare(confirmation)
        selected = selection["decision"]["lector"]
        if set(confirmation["decision"]["balance"]) != {BASE, selected}:
            raise ValueError("La confirmación debe comparar el seleccionado con 629")
        if set(confirmation["replicas"]) & set(selection["replicas"]):
            raise ValueError("Se repite una réplica entre selección y confirmación")
    return stages


def render(work=WORK, dest=None, cycle=635):
    if cycle not in (635, 636):
        raise ValueError("Ciclo desconocido")
    root = Path(work)
    result = Path(dest) if dest is not None else root / f"Capilar{cycle}.html"
    if result.suffix.lower() != ".html" or result.is_symlink():
        raise ValueError("Elegir una salida HTML")
    data = read_stages(root, cycle)
    payload = json.dumps(data, allow_nan=False, separators=(",", ":"))
    page = (HERE / "panel635.html.in").read_text(encoding="utf-8")
    if page.count("/*DATOS*/") != 1:
        raise ValueError("Marcador de datos inválido")
    result.write_text(
        page.replace("{{CICLO}}", str(cycle)).replace(
            "/*DATOS*/", payload.replace("<", r"\u003c")
        ),
        encoding="utf-8",
    )
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--ciclo", type=int, default=635, choices=(635, 636))
    cli.add_argument("--directorio", type=Path, default=WORK)
    cli.add_argument("--salida", type=Path)
    args = cli.parse_args()
    print(render(args.directorio, args.salida, args.ciclo))

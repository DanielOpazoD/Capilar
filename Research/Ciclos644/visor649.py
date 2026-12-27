"""Panel local de 649, con confirmación 650 si existe. Solo usa los informes.

Desde Research/Ciclos644, ejecutar python3 -B visor649.py
Admite --directorio CARPETA y --salida ARCHIVO.html. Funciona sin NumPy.
"""

import argparse
import copy
import json
import sys
from pathlib import Path

from evaluar649 import BASE, rank, swap_models, swap_report

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos644"


def _aggregate(report):
    sys.path.insert(0, str(HERE.parent / "Ciclos637"))
    try:
        from visor642 import prepare as previous
    finally:
        sys.path.pop(0)
    return previous(swap_report(copy.deepcopy(report)))


def prepare(report):
    """Validar los totales y reconstruir ganancias y pérdidas por identidad."""
    replicas, decision = report["replicas"], report["decision"]
    if next(iter(decision["balance"])) != BASE:
        raise ValueError("La referencia debe ser 641S")
    data = _aggregate(report)
    data["decision"] = decision
    data["orden"] = rank(decision)
    for r, by_origin in data["views"].items():
        keys = list(replicas) if r == "total" else [r]
        for origin, by_camera in by_origin.items():
            for camera, models in by_camera.items():
                models = by_camera[camera] = swap_models(models)
                cells = [replicas[k][camera] for k in keys]
                sources = [
                    c["modelos"] if origin == "total" else c["origen"][origin]
                    for c in cells
                ]
                for m, stats in models.items():
                    for segment, t in stats["tramos"].items():
                        prev = models[BASE]["tramos"][segment]["estricto"]
                        for metric in ("nuevosAciertos", "aciertosPerdidos"):
                            t[metric] = sum(s[m]["tramos"][segment][metric] for s in sources)
                        if (
                            t["nuevosAciertos"] - t["aciertosPerdidos"] != t["estricto"] - prev
                            or not 0 <= t["nuevosAciertos"] <= t["estricto"]
                            or not 0 <= t["aciertosPerdidos"] <= prev
                        ):
                            raise ValueError("Cambio de aciertos incoherente")
    by_camera = data["views"]["total" if len(replicas) > 1 else next(iter(replicas))]["general"]
    for field, metric in (("deltaCifrasGeneral", "cifras"), ("deltaAciertosGeneral", "estricto")):
        for m in decision["balance"]:
            diff = sum(
                c[m]["tramos"]["todas"][metric] - c[BASE]["tramos"]["todas"][metric]
                for c in by_camera.values()
            )
            if decision[field][m] != diff:
                raise ValueError("Totales incoherentes en el grupo general")
    return data


def read_stages(work):
    first = json.loads((work / "Resultados649.json").read_bytes())
    data = prepare(first)
    path = work / "Resultados650.json"
    if path.exists():
        second = json.loads(path.read_bytes())
        if set(first["replicas"]) & set(second["replicas"]):
            raise ValueError("La confirmación repite réplicas de selección")
        if not set(second["decision"]["balance"]) <= set(first["decision"]["balance"]):
            raise ValueError("Lector desconocido en la confirmación")
        data["confirmation"] = prepare(second)
        data["adopted"] = second.get("adopcion")
        if data["adopted"] is not None:
            name = data["adopted"]["lector"]
            if name != BASE and (
                name not in data["orden"] or name not in data["confirmation"]["orden"]
            ):
                raise ValueError("El lector adoptado no superó ambas etapas")
    return data


def render(work=WORK, dest=None):
    root = Path(work)
    data = read_stages(root)
    filename = "Capilar650.html" if "confirmation" in data else "Capilar649.html"
    result = Path(dest) if dest is not None else root / filename
    if result.suffix.lower() != ".html" or result.is_symlink():
        raise ValueError("Elegir una salida HTML")
    payload = json.dumps(data, allow_nan=False, separators=(",", ":"))
    page = (HERE / "panel649.html.in").read_text(encoding="utf-8")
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

"""Panel local de Capilar 642. Ejecutar desde Research/Ciclos637.

    python3 -B visor642.py
    python3 -B visor642.py --directorio CARPETA --salida Visor.html

Usa los resultados de selección y, cuando existe, de confirmación.
"""

import argparse
import copy
import json
import sys
from pathlib import Path

from evaluar642 import BASE, swap_models, swap_report

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos637"


def _aggregate(report):
    # El visor también se ejecuta sin entorno.sh ni la pila de entrenamiento.
    sys.path.insert(0, str(HERE.parent / "Ciclos630"))
    try:
        from visor635 import prepare as aggregate
    finally:
        sys.path.pop(0)
    return aggregate(report)


def prepare(report):
    """Aplicar los mismos controles y promedios por réplica que en 635."""
    if BASE not in report["decision"]["balance"]:
        raise ValueError("Falta la referencia 636")
    data = _aggregate(swap_report(copy.deepcopy(report)))
    data["decision"] = report["decision"]
    for replica in data["views"].values():
        for origin in replica.values():
            for camera, models in origin.items():
                origin[camera] = swap_models(models)
    if "swift" in report:
        data["swift"] = report["swift"]
    return data


def render(work=WORK, dest=None):
    root = Path(work)
    panel_name = (
        "Capilar643.html"
        if (root / "Resultados643.json").exists()
        else "Capilar642.html"
    )
    result = Path(dest) if dest is not None else root / panel_name
    if result.suffix.lower() != ".html" or result.is_symlink():
        raise ValueError("Elegir una salida HTML")
    report = json.loads((root / "Resultados642.json").read_bytes())
    data = prepare(report)
    example = root / "Caso643.json"
    if example.exists():
        data["example"] = json.loads(example.read_bytes())
    confirm = root / "Resultados643.json"
    if confirm.exists():
        second = json.loads(confirm.read_bytes())
        selected = second["adopcion"]
        if (
            selected["elegido642"] != data["decision"]["lector"]
            or selected["lector"] not in second["decision"]["balance"]
        ):
            raise ValueError("Confirmación incompatible")
        data["confirmation"] = prepare(second)
        data["adopted"] = selected
    data = json.dumps(data, allow_nan=False, separators=(",", ":"))
    panel = (HERE / "panel642.html.in").read_text(encoding="utf-8")
    if panel.count("/*DATOS*/") != 1:
        raise ValueError("Marcador de datos inválido")
    result.write_text(
        panel.replace("/*DATOS*/", data.replace("<", r"\u003c")), encoding="utf-8"
    )
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directorio", type=Path, default=WORK)
    cli.add_argument("--salida", type=Path)
    args = cli.parse_args()
    print(render(args.directorio, args.salida))

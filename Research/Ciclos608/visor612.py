"""Visor local. Solo los ejemplos simulados y las comparaciones agregadas."""

import argparse
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos608"
DEST = HERE / "Capilar612.html"


def render(work=WORK, dest=DEST):
    work = Path(work)
    samples = json.loads((work / "Ejemplos612.json").read_bytes())
    results = json.loads((work / "Resultados612.json").read_bytes())
    if not samples or not results.get("total", {}).get("completa"):
        raise ValueError("Se requieren ejemplos y la evaluación completa")
    for r in samples:
        for key in ("nombre", "serie", "id", "caso", "verdad", "base", "actual"):
            if key not in r:
                raise ValueError(f"Falta {key} en un ejemplo")
        for key in ("observado", "plano", "red", "ideal"):
            if len(r[key]) != 101 or not all(map(math.isfinite, r[key])):
                raise ValueError(f"Curva incorrecta en {r['id']} · {key}")
    for r in results.values():
        if not {"607", "612"}.issubset(r["modelos"]):
            raise ValueError("Falta un lector para la comparación")
    source = (HERE / "panel612.html.in").read_text()
    data = json.dumps(
        {"samples": samples, "results": results},
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    marker = "/*DATOS612*/"
    if source.count(marker) != 1:
        raise ValueError("Falta la posición reservada para los datos")
    Path(dest).write_text(source.replace(marker, data.replace("<", r"\u003c")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directorio", type=Path, default=WORK)
    parser.add_argument("--salida", type=Path, default=DEST)
    args = parser.parse_args()
    render(args.directorio, args.salida)

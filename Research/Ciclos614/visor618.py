"""Visor local del reto de adaptación de color. No lee vídeo ni señales personales."""

import argparse
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos614"
DEST = HERE / "Capilar618.html"
BANKS = ("total", "central618", "luz618", "par618", "swift618", "tono618")


def _finite(x):
    return type(x) in (float, int) and math.isfinite(x)


def _validate(examples, results):
    if not isinstance(examples, list) or not examples:
        raise ValueError("Faltan ejemplos del procesamiento local")
    for item in examples:
        for k in ("nombre", "id", "caso", "verdad", "normal", "adaptada", "ideal"):
            if k not in item:
                raise ValueError(f"Falta {k} en un ejemplo")
        for k in ("normal", "adaptada", "ideal"):
            z = item[k] if k == "ideal" else item[k]["z"]
            if len(z) != 101 or not all(
                len(row) == 13 and all(_finite(x) for x in row) for row in z
            ):
                raise ValueError(f"Malla {k} inválida, toma {item['id']}")
            if k != "ideal":
                for t in (item[k]["base"], item[k]["actual"]):
                    if t is not None and not (_finite(t) and 0 < t <= 8):
                        raise ValueError(
                            f"Estimación fuera de rango, toma {item['id']}"
                        )
        if item["verdad"] is not None and not _finite(item["verdad"]):
            raise ValueError("Referencia de tiempo inválida")
    for bank in BANKS:
        for model in ("612R", "618"):
            m = results[bank]["modelos"][model]
            if not {"cifras", "estricto", "mae", "n"}.issubset(m["tramos"]["todas"]):
                raise ValueError(f"Faltan métricas en {bank} y {model}")
            if not {"fp", "anticipa", "controles", "tardios"}.issubset(m):
                raise ValueError(f"Faltan controles en {bank} y {model}")


def render(work=WORK, dest=DEST):
    work = Path(work)
    examples = json.loads((work / "Ejemplos618.json").read_bytes())
    results = json.loads((work / "Resultados618.json").read_bytes())
    _validate(examples, results)
    payload = json.dumps(
        {"examples": examples, "results": results},
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )
    source = (HERE / "panel618.html.in").read_text()
    marker = "/*DATOS618*/"
    if source.count(marker) != 1:
        raise ValueError("Marcador del visor incorrecto")
    Path(dest).write_text(source.replace(marker, payload.replace("<", r"\u003c")))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directorio", type=Path, default=WORK)
    cli.add_argument("--salida", type=Path, default=DEST)
    args = cli.parse_args()
    render(args.directorio, args.salida)

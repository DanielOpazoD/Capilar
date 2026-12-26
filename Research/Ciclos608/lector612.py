"""Lectura retrospectiva de Directa 570. Se permite exportar la curva por sitio."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from lector601 import audit
from lector607 import evidence607
from medicion601 import NEAR
from nativo594 import read

from decision611 import decide
from reconstruir610 import optics, restore

NOTICE = "Investigación en simulación. Se estima el cambio relativo de color bajo luz fija. Sin validación clínica."


def predict(z, q, pos, mode="612R"):
    base = evidence607(z, q, pos)
    if base is None:
        return None, None, "La señal no supera los controles de entrada"
    t, s, valid, _, _ = base
    f, curves = restore(z[None], q[None], pos[None])
    d = decide(t, s, valid, f, mode)
    if not valid[0]:
        return (
            None,
            curves["red"][0],
            "Señal, concordancia o duración fuera de los criterios de lectura",
        )
    if not np.isfinite(d[0]):
        return (
            None,
            curves["red"][0],
            "Evidencia insuficiente de recuperación antes del límite",
        )
    return float(d[0]), curves["red"][0], None


def export(path, z, clean):
    from observacion576 import C

    raw, plane = optics(z[None])
    fields = [
        f"{a}_{k}"
        for a in ("observado", "plano", "reconstruido")
        for k in ("RG", "BG", "G")
    ]
    with path.open("x", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(["tiempo_s", "zona", "x", "y", *fields])
        for i in range(101):
            for j, (x, y) in enumerate(C):
                w.writerow(
                    [i / 10, j, x, y, *raw[0, i, j], *plane[0, i, j], *clean[i, j]]
                )


def analyze(doc, release_us, mode="612R", csv_file=None):
    if not isinstance(doc, dict):
        raise TypeError("Se requiere una exportación JSON de Directa 570")
    z, q, pos, why = read(doc, release_us)
    t = clean = None
    if not why:
        t, clean, why = predict(z, q, pos, mode)
    result = {
        "lector": mode,
        "estado": "sin cifra" if t is None else "estimación experimental",
        "T90_s": t,
        "cercaDe8": None if t is None else t >= NEAR,
        "retiradaUS": release_us,
        "uso": NOTICE,
    }
    if why:
        result["motivo"] = str(why)
    if csv_file is not None and clean is not None:
        export(csv_file, z, clean)
        result["contrastesExportados"] = 101 * 13
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archivo", type=Path)
    cli.add_argument("--retirada-us", type=int, required=True)
    cli.add_argument(
        "--modo", default="612R", choices=("612", "612R", "611S", "611B", "611T")
    )
    cli.add_argument(
        "--guardar-color",
        type=Path,
        help="CSV nuevo de 1.313 contrastes relativos por zona e instante",
    )
    cli.add_argument(
        "--referencia-s",
        type=float,
        help="Solo para auditar una predicción ya efectuada",
    )
    args = cli.parse_args()
    try:
        result = audit(
            analyze(
                json.loads(args.archivo.read_bytes()),
                args.retirada_us,
                args.modo,
                args.guardar_color,
            ),
            args.referencia_s,
        )
    except (OSError, TypeError, ValueError) as error:
        cli.error(str(error))
    print(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))

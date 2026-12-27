"""Política de investigación 582 para una exportación del módulo de cámara 570."""

import argparse
import json
from pathlib import Path

import numpy as np

from arbol579 import assess
from contraste581 import signals
from decision579 import decide
from decision582 import select
from inferir577 import predict_pair
from nativo580 import ERRORS, observe580


def read(x, longer):
    entry = {
        "candidatoExperimentalT90": None,
        "confirmadoAlSegundo": None,
        "uso": "Solo investigación. Puede confundir luz y tejido. Sin validación clínica.",
    }
    for k, z in ((8, x), (10, longer)):
        if z is None or z.shape != (k * 10 + 1, 60) or not np.isfinite(z).all():
            entry[f"etapa{k}"] = "datos insuficientes"
            break
        if k == 10 and not np.array_equal(z[:81], x):
            entry["etapa10"] = "cambio de prefijo"
            break
        batch = z[None]
        q = assess(batch)
        net = decide(predict_pair(batch, k == 10), q, k == 10)
        light = signals(batch, q["d"], q["shape"])
        v = select(light, q, net, k == 10)
        entry[f"etapa{k}"] = str(v["reason"][0])
        if np.isfinite(v["time"][0]):
            entry.update(
                candidatoExperimentalT90=round(float(v["time"][0]), 4),
                confirmadoAlSegundo=k,
            )
            break
    return entry


def analyze(doc, release):
    try:
        x, longer, meta = observe580(doc, release)
    except ERRORS:
        return read(None, None)
    result = read(x, longer)
    if not result["confirmadoAlSegundo"]:
        for key in ("fallo", "falloLargo"):
            if key in meta:
                result["detalle"] = meta[key]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    parser.add_argument(
        "--retirada-us",
        type=int,
        required=True,
        help="cameraUS externo del primer cuadro de retirada del dedo del operador",
    )
    args = parser.parse_args()
    try:
        data = json.loads(args.archivo.read_text())
    except (OSError, ValueError):
        parser.error("No se pudo leer el archivo")
    print(
        json.dumps(
            analyze(data, args.retirada_us),
            ensure_ascii=False,
            allow_nan=False,
            indent=2,
        )
    )

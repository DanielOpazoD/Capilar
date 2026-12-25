"""Lee una señal 570 individual con un origen externo. Solo investigación, sin diagnóstico."""

import argparse
import json
from pathlib import Path

import numpy as np

from arbol579 import assess
from decision579 import decide
from inferir577 import predict_pair
from nativo580 import ERRORS, observe580


def read(x, longer=None):
    result = {
        "estado": "sin cifra",
        "candidatoExperimentalT90": None,
        "confirmadoAlSegundo": None,
        "uso": "Investigación con retirada anotada. Sin validación clínica.",
    }
    for t, z in ((8, x), (10, longer)):
        if z is None or z.shape != (t * 10 + 1, 60) or not np.isfinite(z).all():
            result[f"etapa{t}"] = "serie incompleta"
            break
        if t == 10 and not np.array_equal(x, z[:81]):
            result["etapa10"] = "cambió el prefijo"
            break
        data = z[None]
        d = decide(predict_pair(data, t == 10), assess(data), t == 10)
        result[f"etapa{t}"] = str(d["reason"][0])
        if np.isfinite(d["time"][0]):
            result.update(
                estado="candidata",
                candidatoExperimentalT90=round(float(d["time"][0]), 4),
                confirmadoAlSegundo=t,
            )
            break
    return result


def analyze(doc, release):
    try:
        x, z, meta = observe580(doc, release)
    except ERRORS:
        out = read(None)
        out["detalle"] = (
            "Formato incompatible. Se requiere la señal de laboratorio 570."
        )
        return out
    out = read(x, z)
    for k in ("fallo", "falloLargo"):
        if k in meta and out["estado"] == "sin cifra":
            out["detalle"] = meta[k]
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    parser.add_argument(
        "--retirada-us",
        type=int,
        required=True,
        help="cameraUS del primer cuadro de retirada del dedo del operador",
    )
    args = parser.parse_args()
    try:
        data = json.loads(args.archivo.read_text())
    except (OSError, ValueError):
        parser.error("No se pudo leer un archivo JSON")
    print(
        json.dumps(
            analyze(data, args.retirada_us),
            ensure_ascii=False,
            indent=2,
            allow_nan=False,
        )
    )

"""Medición experimental aislada. Requiere incrementos de dos iluminadores con referencia."""

import argparse
import json
from pathlib import Path

import numpy as np

from decision588 import hybrid
from fotometria587 import gauges
from inferir585 import predict


def read(times, light, brightness):
    result = {
        "candidatoT90": None,
        "estado": "entrada incompleta",
        "uso": "Investigación. Puede confundir luz y tejido. Sin validación clínica.",
    }
    if any(
        not isinstance(x, np.ndarray) or x.dtype.kind not in "fiu"
        for x in (times, light, brightness)
    ):
        return result
    if (
        times.shape != (101,)
        or light.shape != (101, 12)
        or brightness.shape != (101, 4)
    ):
        return result
    if not np.allclose(times, np.arange(101) / 10, atol=1.0e-5, rtol=0):
        return {
            **result,
            "estado": "se necesita un registro de 0 a 10 s desde la retirada",
        }
    if (
        not np.isfinite(light).all()
        or not np.isfinite(brightness).all()
        or not np.all(light[:, 9:] == 1)
        or np.any(light[:, 3:9] < 0)
    ):
        return result
    if np.max(abs(light)) > 10 or np.max(abs(brightness)) > 10:
        return {**result, "estado": "escala fuera de rango"}
    x = light.astype(np.float32)[None]
    q = gauges(x, brightness.astype(np.float32)[None])
    p = np.zeros((1, 4, 4, 13))
    for i in (2, 3):
        p[:, i] = predict(x, i)
    values = hybrid(q, p)
    result["estado"] = str(values["motivo"][0])
    if np.isfinite(values["c588"][0]):
        result["candidatoT90"] = round(float(values["c588"][0]), 5)
        result["observacionHasta"] = 10
        result["dispersionOrientativaS"] = round(float(q["sigma"][0]), 4)
    return result


def file(path):
    try:
        with np.load(path, allow_pickle=False) as f:
            return read(f["tiempo"], f["luz"], f["brillo"])
    except (OSError, ValueError, KeyError, TypeError, EOFError):
        return read(None, None, None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    print(
        json.dumps(
            file(parser.parse_args().archivo),
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
    )

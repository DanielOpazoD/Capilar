"""Segunda lectura local del T90 en una película con cifra anterior, fuera de servicio."""

import math

import cv2 as cv
import numpy as np
import torch
from capas66 import save, sha
from paquete71 import sensors
from reposo69 import decode
from textura71 import extract

from banco73 import HERE, ROOT, TEST
from evaluar_b73 import BANKS, NEW
from inferir73 import predict
from lector_b73 import LectorB73
from preparar73 import meta
from relectura73 import read
from reloj73 import records


def review(reader, path, previous):
    """Devuelve una revisión retrospectiva sin cambiar la decisión ni crear eventos."""
    if previous is None:
        return None
    orig = previous["t90"]
    if not (0 < orig <= 10 and math.isfinite(previous["onset"])):
        raise ValueError("Tiempo anterior no interpretable")
    result = dict(previous=orig, net=orig, half=orig, revised=False)
    if orig < 5.5:
        return result
    row = reader.observar(*decode(path))
    if "obs" not in row:
        return result
    q = row["obs"]
    values = sensors(
        extract(path, row["seg"], row["points"])[None], q["clean"], q["vis"]
    )
    z = predict(reader.models73, values, stress=False)[0, 0]
    estimate = float(np.median(z[:, 1:3])) + row["seg"]["start"] - previous["onset"]
    if 0 < estimate <= 10:
        result.update(
            net=estimate,
            half=orig + max(-0.5, min(0.5, (estimate - orig) / 2)),
            revised=True,
        )
    return result


def test(groups):
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    reader = LectorB73()
    assert review(reader, None, None) is None
    assert not review(reader, None, dict(t90=4, onset=1))["revised"]
    stats = {}
    for g in groups:
        expected = {r["key"]: r for r in records(g, reader.models73)}
        errors = []
        for name in TEST:
            for row in read(meta(g, name))["rows"]:
                prev = row["old"]
                if not prev:
                    continue
                p = BANKS[g][0] / name / "clips" / (row["key"] + ".mp4")
                assert sha(p) == row["sha"]
                old = prev.copy()
                actual = review(reader, p, prev)
                assert prev == old
                prior = expected.pop(row["key"])
                errors.append(max(abs(actual[k] - prior[k]) for k in ("net", "half")))
        assert not expected and max(errors) < 1 / 30
        stats[g] = dict(checked=len(errors), maxDifference=max(errors))
        print(g, stats[g], flush=True)
    return stats


if __name__ == "__main__":
    import sys

    previous = ROOT / "tiempos-previos.json"
    if "--previa" in sys.argv:
        save(previous, test(["inicial", "segunda", "examen"]))
    else:
        history = (
            read(previous)
            if previous.exists()
            else test(["inicial", "segunda", "examen"])
        )
        save(HERE / "TiemposIndividuales.json", dict(**history, **test(NEW)))

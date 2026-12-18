"""Prueba original con la configuración del lote y auditoría adicional de la CPU."""

from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from unittest.mock import patch

import cv2 as cv
import inferir67
import inferir68
import numpy as np
import torch
from banco63 import pool_init
from capas66 import save

import pruebas71
from banco71 import HERE, ROOT, TEST
from lector71 import Lector71
from local71 import LectorLocal71
from lotes71 import table
from politica71 import checked, decide


@lru_cache
def cpu():
    return Lector71("cpu")


def compare(job):
    path, key, expected, t, z, why = job
    out = cpu().analizar(path)
    q = out.get("trial")
    positive = out.get("reason71") == "adicional"
    event = decide(out["vote"], out["signal"], q, cpu().rules71)[0] if q else None
    assert bool(event) == positive
    return dict(
        key=key,
        changed=bool(expected) != positive,
        prior=bool(expected),
        cpu=positive,
        old=why,
        now=out.get("reason71"),
        dt=abs(t - event["t90"]) if positive and expected else None,
        dz=float(np.abs(np.array(q["z"]) - z).max()) if q and z else None,
    )


def audit():
    cfg = checked()
    jobs = []
    for name in TEST:
        for r, b, p, _ in table(name):
            event, why = decide(p["reference"], p["signal"], p["trial"], cfg)
            key = r["key"]
            q = p["trial"]
            jobs.append(
                (
                    ROOT / name / "clips" / (key + ".mp4"),
                    key,
                    bool(event),
                    event and event["t90"],
                    q and q["z"],
                    why,
                )
            )
    with ProcessPoolExecutor(9, initializer=pool_init) as pool:
        rows = []
        for i, r in enumerate(pool.map(compare, jobs)):
            rows.append(r)
            if i % 240 == 239:
                print(i + 1, flush=True)
    changed = [v for v in rows if v["changed"]]
    times = [v["dt"] for v in rows if v["dt"] is not None]
    dz = [v["dz"] for v in rows if v["dz"] is not None]
    result = dict(
        tracker=inferir67.DEVICE,
        optics=inferir68.DEVICE,
        compared=len(rows),
        changed=len(changed),
        keys=[v["key"] for v in changed],
        original=sum(v["prior"] for v in rows),
        cpu=sum(v["cpu"] for v in rows),
        paired=len(times),
        maxTimeDelta=max(times, default=None),
        comparedLogits=len(dz),
        maxLogitDelta=max(dz, default=None),
        logitToleranceExceeded=sum(d > 0.0015 for d in dz),
    )
    save(ROOT / "cpu.json", rows)
    save(HERE / "Dispositivos.json", result)
    print(result, flush=True)


if __name__ == "__main__":
    import sys

    cv.setNumThreads(1)
    torch.set_num_threads(2)
    if "--cpu" in sys.argv:
        audit()
    else:
        # Inyectar solo el constructor del lector. No se modifican umbrales, aserciones, entradas ni pesos.
        with patch.object(pruebas71, "Lector71", LectorLocal71):
            pruebas71.smoke()
            pruebas71.check()

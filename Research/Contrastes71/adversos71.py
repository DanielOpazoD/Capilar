"""Prueba de desarrollo. Estresar los negativos más difíciles a partir de predicciones fuera de ajuste de pesos."""

from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from unittest.mock import patch

import cv2 as cv
import numpy as np
from banco63 import pool_init
from capas66 import save
from lector70 import Lector70

from banco71 import ROOT
from controles71 import MODES, Capture
from historico71 import eligible, source
from inferir71 import load, predict
from lotes71 import table
from paquete71 import sensors
from politica71 import evidence, measures, screen
from seleccion71 import DEV, SAFETY
from textura71 import extract


@lru_cache
def get_reader():
    return Lector70(), load()


def stress(job):
    name, r, mode = job
    actor, m = get_reader()
    path = (
        (source(name[5:])[0] if name.startswith("prev-") else ROOT / name)
        / "clips"
        / (r["key"] + ".mp4")
    )
    from reposo69 import decode

    with patch.object(cv, "VideoCapture", lambda path: Capture(path, mode, r["start"], r["xy"][0])):
        row = actor.observar(*decode(path))
        v, s = row.get("vote"), row.get("signal")
        record = dict(key=r["key"], name=name, mode=mode, admitted=False, prior=bool(row["event"]))
        if not eligible(v, s):
            return record
        obs = row["obs"]
        x = sensors(extract(path, row["seg"], row["points"])[None], obs["clean"], obs["vis"])
        np.save(ROOT / "estres" / (mode + "-" + r["key"] + ".npy"), x[0], allow_pickle=False)
        q = predict(m, x)[0]
        a = measures(v, s, q)
        record.update(admitted=screen(v, s, q, a) is None, a=a, score=evidence(a))
        return record


def run():
    (ROOT / "estres").mkdir(exist_ok=True)
    jobs = []
    for name in DEV + SAFETY:
        difficult = []
        for r, prior, p, _ in table(name):
            if r["T"] is not None or not p["trial"] or not eligible(p["reference"], p["signal"]):
                continue
            a = measures(p["reference"], p["signal"], p["trial"])
            difficult.append((evidence(a), r))
        for _, r in sorted(difficult, key=lambda e: -e[0])[:14]:
            jobs.extend((name, r, mode) for mode in MODES)
    with ProcessPoolExecutor(6, initializer=pool_init) as pool:
        rows = list(pool.map(stress, jobs))
    save(ROOT / "adversos.json", rows)
    print(
        len(rows),
        sum(v["admitted"] for v in rows),
        max((v["score"] for v in rows if v["admitted"]), default=None),
    )


if __name__ == "__main__":
    run()

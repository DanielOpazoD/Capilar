"""Prueba independiente del rebote en todas las recuperaciones con sobrepaso, sin seleccionar por éxito."""

import os
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import cv2 as cv
import numpy as np
import torch
from banco63 import pool_init
from banco68 import Shade
from banco69 import paint
from capas66 import save, sha
from evaluar61 import score
from politica70 import profile

from banco72 import HERE, ROOT, TEST, fields, series
from embudo72 import first
from lector_b72 import LectorB72
from lotes72 import read

BASE = ROOT / "confirmacion"
WORK = BASE / "gemelos"


def generate(job):
    name, j, r = job
    cfg, h, _, _ = list(series(name, r["seed"]))[j]
    assert cfg["mode"] == "rebote" and cfg["key"] == r["key"] and r["T"] == cfg["goal"]
    h.baseMaps = {}
    fixed = dict(cfg, flare=0.0)
    t = np.arange(-1, 301) / 30
    one, two = fields(h, cfg, t)[3], fields(h, fixed, t)[3]
    assert np.array_equal(one[t <= r["T"]], two[t <= r["T"]]) and np.any(two > one)
    camera = Shade(fixed, h)
    camera.refine = True
    pack = paint(h, fixed, WORK, camera, fields)
    return name, r, pack["sha256"]


def scalar(reader, path, r, checksum):
    assert sha(path) == checksum
    result = reader.analizar(path)
    v, s = result.get("vote"), result.get("signal")
    cause = first(v, s)
    z = score(r, result["event"])
    return dict(
        tracked=bool(v),
        snr=profile(v, s)["snr"] if v and s else None,
        entry=cause is None,
        accepted=bool(result["extra"]),
        offered=bool(result.get("acceptedA")),
        reason=cause or result["reasonB"],
        valid=z["valid"],
        hit=z["hit"],
        fp=z["fp"],
        time=z["seconds"],
    )


def summarize(rows):
    def pair(k):
        return dict(
            both=sum(v["a"][k] and v["b"][k] for v in rows),
            onlyRebound=sum(v["a"][k] and not v["b"][k] for v in rows),
            onlyPlain=sum(not v["a"][k] and v["b"][k] for v in rows),
        )

    return dict(
        pairs=len(rows),
        hands=len({v["seed"] for v in rows}),
        **{k: pair(k) for k in ("tracked", "entry", "offered", "accepted", "valid", "hit", "fp")},
        reasons={k: dict(Counter(v[k]["reason"] for v in rows)) for k in ("a", "b")},
    )


def main():
    cv.setNumThreads(1)
    torch.set_num_threads(1)
    WORK.mkdir(exist_ok=True)
    jobs = [
        (name, i % 6, r)
        for name in TEST
        for i, r in enumerate(read(BASE / (name + ".json")))
        if r["mode"] == "rebote"
    ]
    assert jobs and all(r["T"] and j in (0, 2) for _, j, r in jobs)
    print("Pares", len(jobs), flush=True)
    reader = LectorB72()
    results = []
    with ProcessPoolExecutor(int(os.getenv("NCPU", "2")), initializer=pool_init) as pool:
        for n, (name, r, checksum) in enumerate(pool.map(generate, jobs)):
            path = r["key"] + ".mp4"
            a = scalar(reader, BASE / name / "clips" / path, r, r["sha"])
            b = scalar(reader, WORK / path, r, checksum)
            results.append(dict(seed=r["seed"], key=r["key"], T=r["T"], glove=r["glove"], a=a, b=b))
            if n % 20 == 19:
                print(n + 1, flush=True)
    save(WORK / "datos.json", results)
    out = {
        "all": summarize(results),
        "glove": summarize([v for v in results if v["glove"]]),
        "bare": summarize([v for v in results if not v["glove"]]),
    }
    save(HERE / "Gemelos.json", out)
    print(out["all"]["accepted"])


if __name__ == "__main__":
    main()

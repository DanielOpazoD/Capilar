"""Volver a leer las películas anteriores que podrían optar a una decisión adicional."""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import banco70
import lotes70
import numpy as np
import seguridad70
from banco63 import pool_init
from capas66 import sha
from inferir67 import load, run
from politica70 import profile
from reposo69 import decode, points, segment

from banco71 import ROOT
from paquete71 import sensors
from textura71 import extract

banco70.SETS["seguro"] = seguridad70.IDS
LEGACY = (*banco70.TEST, *lotes70.PAST)
DEV = ("calibra", "seguro", "69-ajuste", "69-limites")


def eligible(v, s):
    if (
        not v
        or not s
        or v["interrupted"]
        or v["support"] < 10
        or v["regions"] < 7
        or v["drop"] < 0.10
        or v["stable"] > 3
        or v["clip"] > 0.24
    ):
        return False
    a = profile(v, s)
    return bool(a["snr"] > 2.5 and min(a["old"], a["t"]) > 5 and a["value"] > -1)


@lru_cache
def models():
    return [load(i) for i in range(3)]


def compute(job):
    path, checksum, origin = job
    assert sha(path) == checksum
    t, x = decode(path)
    seg = segment(t, x)
    z, q = run(models(), x[seg["ids"]][None])
    p = points(t, x, seg, z[0], q[0])
    assert np.linalg.norm(np.asarray(origin) - p["origin"]) < 0.01
    return extract(path, seg, p)


def cache(name):
    return ROOT / ("lectura-" + name + ".npz")


def source(name):
    path, key, seeds = lotes70.source(name)
    raw = lotes70.HIST / key[2:] if key.startswith("h-") else path / key
    return raw, path / "puntos" / key, seeds


def run_bank(name, pool):
    # Los exámenes 70 completos permiten estudiar la incertidumbre incluso sin propuestas.
    raw, folder, seeds = source(name)
    records = json.loads((folder / "index.json").read_text())["rows"]
    observed = json.loads(lotes70.archive(name).read_text())
    entries = json.loads(raw.with_suffix(".json").read_text())
    assert len(records) == len(observed) == len(entries)
    wanted = []
    jobs = []
    base = {}
    for seed in seeds:
        meta = json.loads((folder / f"{seed}.json").read_text())
        for j, item in enumerate(meta):
            base[item["key"]] = (seed, j)
    for r, item, p in zip(entries, records, observed, strict=True):
        assert r["key"] == item["key"] == p["key"]
        if (name in banco70.TEST and p["signal"]) or eligible(p["reference"], p["signal"]):
            key = r["key"]
            jobs.append((raw / "clips" / (key + ".mp4"), r["sha"], item["origin"]))
            wanted.append(key)
    arr = []
    for key, native in zip(wanted, pool.map(compute, jobs), strict=True):
        seed, j = base[key]
        with np.load(folder / f"{seed}.npz", allow_pickle=False) as f:
            arr.append(sensors(native, f["clean"][j, 0], f["vis"][j, 0]))
    tmp = cache(name).with_suffix(".part.npz")
    np.savez(tmp, keys=np.asarray(wanted), x=np.asarray(arr, dtype="e").reshape(-1, 38, 13, 24))
    tmp.replace(cache(name))


if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.getenv("WORKERS", "5")), initializer=pool_init) as pool:
        for name in sys.argv[1:] or (*DEV, *LEGACY):
            if not cache(name).exists():
                tic = time.monotonic()
                run_bank(name, pool)
                print(name, round(time.monotonic() - tic, 1), flush=True)

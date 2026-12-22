"""Caché por contenido de película. Solo geometría y perfiles de esa toma, sin etiquetas."""

import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos312"
FRESH = ("examen", "confirmacion", "frontera")
COPIES = ("copias299", "copias305", "copias311")
TOKEN = hashlib.sha256(
    (ROOT / "tejido312.py").read_bytes() + (ROOT / "registro313.py").read_bytes()
).hexdigest()[:16]
TRACKS = CACHE / "seguimiento" / TOKEN


def want(a):
    from regla309 import spatial

    _, support = spatial(a)
    return support | (a["admitted"].astype(bool) & (a["t"] >= 5.5) & (a["t"] < 8))


def historical(k):
    from archivo311 import inputs_for

    return inputs_for(k.removesuffix("311"))


def sources(k):
    from rutas317 import archive_paths, development_paths

    if k == "dev":
        from explorar303 import data

        a, _, _, h = data()
        return a, development_paths(a, h)
    if k in FRESH:
        import archivo311
        from archivo311 import inputs_for

        place = archivo311.CACHE
        try:
            archivo311.CACHE = CACHE
            a, _, p = inputs_for(k)
        finally:
            archivo311.CACHE = place
    else:
        a, _, p = historical(k)
    info = json.loads(p.with_suffix(".json").read_text())
    entries = sorted(
        (r for r in info if r["index"] is not None), key=lambda r: r["index"]
    )
    assert all(i == r["index"] for i, r in enumerate(entries)) and len(entries) == len(
        a["profile"]
    )
    keys = [r["key"] for r in entries]
    paths = (
        [CACHE / k / "reto/clips" / (id_ + ".mp4") for id_ in keys]
        if k in FRESH
        else archive_paths(k, keys)
    )
    return a, paths


def extract(path):
    from atlas181 import detail
    from datos186 import transform

    from registro313 import examine

    result, reason = examine(path)
    if result is None:
        return {"reason": reason}
    raw, stats, xy = result
    profile = transform(detail(raw))
    assert profile.shape == (4, 38, 92) and np.isfinite(profile).all()
    return dict(reason=reason, views=profile, xy=xy[:, :13].astype("f"), **stats)


def dst(path):
    return TRACKS / (hashlib.sha256(path.read_bytes()).hexdigest() + ".npz")


def run(path):
    dest = dst(path)
    if not dest.exists():
        record = extract(path)
        tmp = dest.with_suffix(f".{os.getpid()}.tmp.npz")
        np.savez(tmp, **record)
        tmp.replace(dest)
    return dest


def init():
    import cv2 as cv
    import torch

    torch.set_num_threads(1)
    cv.setNumThreads(1)


def jobs(name):
    a, paths = sources(name)
    mask = want(a)
    for j in np.flatnonzero(mask):
        if not paths[j]:
            raise FileNotFoundError((name, j))
        yield paths[j]


def archive():
    from archivo311 import OLD

    return [*OLD, *(k + "311" for k in FRESH)]


if __name__ == "__main__":
    args = sys.argv[1:]
    names = [
        name
        for group in args
        for name in (archive() if group == "archivo" else [group])
    ]
    init()
    TRACKS.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(
        int(os.environ.get("WORKERS", "3")), initializer=init
    ) as pool:
        for k in names:
            todo = list(jobs(k))
            print(k, len(todo), flush=True)
            for i, _ in enumerate(pool.map(run, todo), 1):
                if i % 100 == 0 or i == len(todo):
                    print(k, i, flush=True)

"""Repetición de la cadena histórica para las duraciones nuevas. Misma rejilla de 64 cuadros de 67."""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import leer65
import numpy as np
import torch
from banco63 import decide, pool_init, read, visit
from capas66 import decode, samples, save, sha
from inferir67 import load, run
from referencia68 import (
    OFFSETS,
    POLICY,
    apply,
    clock,
    features,
    manifest,
    proposals,
    protect,
    reader,
)
from registro67 import register

from banco69 import ROOT, SETS

CACHE = ROOT / "anterior"


def before(arg):
    name, i = arg
    seed = SETS[name][i // 6]
    catalog = ROOT / name / f"{seed}.json"
    for _ in range(1800):
        if catalog.is_file() and catalog.stat().st_size > 30:
            break
        time.sleep(0.8)
    r = json.loads(catalog.read_text())[i % 6]
    path = ROOT / name / "clips" / (r["key"] + ".mp4")
    assert sha(path) == r["sha"]
    e, d = decide(*visit(path), "60")
    hit, why = read(path)
    r.update(
        base={k: float(e[k]) for k in ("onset", "at", "t90")} if e else None, why=d["why"], reason=why
    )
    if hit:
        r.update(onset=hit["onset"], at=hit["at"])
        obs = dict(index=i, **{k: hit[k] for k in ("x", "q", "support", "rest", "z", "zr", "qr")})
    else:
        obs = None
    import cv2 as cv

    stream = cv.VideoCapture(str(path))
    count = int(stream.get(cv.CAP_PROP_FRAME_COUNT))
    stream.release()
    x = decode(path, samples(r["fps"], count))
    return r, obs, x


def prior(name, pool, nets):
    count = len(SETS[name]) * 6
    (CACHE / name).mkdir(exist_ok=True, parents=True)
    clips = CACHE / name / "clips"
    if not clips.exists():
        clips.symlink_to(ROOT / name / "clips", target_is_directory=True)
    assert clips.resolve() == ROOT / name / "clips"
    obs = []
    meta = []
    movies = []
    for i, (r, z, x) in enumerate(pool.map(before, [(name, i) for i in range(count)])):
        if i % 96 == 95:
            print(name, i + 1, flush=True)
        meta.append(r)
        movies.append(x)
        if z:
            obs.append(z)
    rows = meta
    save(CACHE / (name + ".json"), meta)
    np.savez(CACHE / f"{name}-vid.npz", **{k: np.stack([s[k] for s in obs]) for k in obs[0]})
    with patch.object(leer65, "ROOT", CACHE):
        _, events, *_ = leer65.decode_bank(name)
    cfg = json.loads(POLICY.read_text())
    assert cfg["sources"] == manifest()
    data = reader()
    out = []
    for offset in range(0, len(rows), 6):
        x = np.stack(movies[offset : offset + 6])
        z, q = run(nets, x)
        for j in range(6):
            k = offset + j
            prev = events[k]
            if prev is None:
                args = x[j], z[j], q[j], clock(x.shape[1], rows[k]["fps"])
                xy, _ = register(*args)

                def proposal(shift):
                    return dict(observation=features(*args, aligned=xy, shift=shift))

                v = proposals([proposal(0.0)], data)[0]
                if apply(None, v, cfg["rule"]):
                    prev = protect(
                        v, proposals([proposal(delta) for delta in OFFSETS], data), cfg["rule"]
                    )
            out.append(
                dict(
                    key=rows[k]["key"],
                    event=None if prev is None else {p: float(prev[p]) for p in ("onset", "at", "t90")},
                )
            )
    save(ROOT / (name + "-previo.json"), out)


if __name__ == "__main__":
    torch.set_num_threads(2)
    nets = [load(i) for i in range(3)]
    with ProcessPoolExecutor(int(os.getenv("NCPU", "6")), initializer=pool_init) as pool:
        for name in sys.argv[1:]:
            for _ in range(1800):
                if (ROOT / name / "clips").is_dir():
                    break
                time.sleep(1.0)
            start = time.monotonic()
            prior(name, pool, nets)
            print(name, round(time.monotonic() - start, 2), flush=True)

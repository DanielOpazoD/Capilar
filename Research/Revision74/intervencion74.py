"""Pares de MP4 individuales, sin pasar referencia 67 en ninguno de los brazos."""

import os
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import cv2 as cv
import numpy as np
import torch
from capas66 import save, sha

from banco74 import HERE, HOME
from base74 import read
from gemelos74 import OUT, sample


@lru_cache
def reader():
    from lector74 import Lector74

    torch.set_num_threads(1)
    cv.setNumThreads(1)
    m = Lector74()
    token = {"t90": 1.0}
    assert (
        not m.enabled
        and m.medir(None, None, previo=token) is token
        and m.medir(None, None, previo=None) is None
    )
    return m


def analyze(path):
    o = reader().analizar(path)
    x = o["profile74"]
    y = o["event"]
    q = o["quality74"]
    return dict(
        base=bool(o["original73"]),
        clock73=o["review73"],
        t=y["t90"] if y else None,
        at=y["at"] if y else None,
        onset=y["onset"] if y else None,
        reason=o["reason74"],
        start=q["start"] if q else None,
        score=x["evidence"] if x else None,
        estimate=x["t"] if x else None,
    )


def run(task):
    group, name, seed = task
    dest = OUT / "resultado" / f"{seed}.json"
    if dest.exists():
        assert read(dest)["rule"] == sha(HERE / "Politica.json")
        return
    folder = HOME / group / name
    src = folder / f"{seed}.json"
    for _ in range(550):
        if src.exists() and (OUT / f"{seed}.json").exists():
            break
        time.sleep(3)
    metadata = {r["key"]: r for r in read(src)}
    pairs = []
    for row in read(OUT / f"{seed}.json"):
        k = row["key"]
        assert row["T"] == metadata[k]["T"]
        for mode in ("original", "rebote", "debil"):
            p = (folder / "clips" if mode == "original" else OUT / mode) / (k + ".mp4")
            assert sha(p) == (metadata[k]["sha"] if mode == "original" else row[mode])
            row[mode] = analyze(p)
        pairs.append(row)
    save(dest, dict(rule=sha(HERE / "Politica.json"), pairs=pairs))


def summarize(pairs, mode):
    a = [p["original"] for p in pairs]
    b = [p[mode] for p in pairs]

    def delta(field, bias):
        observed = [
            abs(u[field] - v[field] + (u["start"] - v["start"] if bias else 0))
            for u, v in zip(a, b, strict=True)
            if u[field] is not None and v[field] is not None
        ]
        return dict(
            n=len(observed),
            median=float(np.median(observed)) if observed else None,
            p90=float(np.quantile(observed, 0.9)) if observed else None,
            over=sum(x >= 0.5 for x in observed),
        )

    def changes(field):
        return dict(
            original=sum(u[field] is not None for u in a),
            altered=sum(v[field] is not None for v in b),
            lost=sum(
                u[field] is not None and v[field] is None
                for u, v in zip(a, b, strict=True)
            ),
            gained=sum(
                u[field] is None and v[field] is not None
                for u, v in zip(a, b, strict=True)
            ),
            difference=delta(field, False),
        )

    return dict(
        pairs=len(pairs),
        clock73=changes("clock73"),
        clock74=changes("t"),
        internal=delta("estimate", True),
        early=sum(
            v["t"] is not None and v["at"] < r["start"] + r["T"]
            for r, v in zip(pairs, b, strict=True)
        ),
    )


if __name__ == "__main__":
    from politica74 import check

    check()
    (OUT / "resultado").mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv("WORKERS", "2"))) as pool:
        for i, _ in enumerate(pool.map(run, sample())):
            if i % 4 == 3:
                print(i + 1, flush=True)
    pairs = [
        p
        for _, _, seed in sample()
        for p in read(OUT / "resultado" / f"{seed}.json")["pairs"]
    ]
    assert len(pairs) == 128
    summary = {m: summarize(pairs, m) for m in ("rebote", "debil")}
    print(summary, flush=True)
    save(HERE / "Intervencion.json", dict(summary=summary, pairs=pairs))

"""Intervenciones independientes al cruce. Releer los 384 MP4 de la prueba de 74."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from capas66 import save, sha
from evaluar61 import score

from bancos75 import HERE, HOME  # isort: skip
from banco74 import HOME as OLD
from base74 import read
from controles_b74 import model
from gemelos74 import OUT, sample
from politica_b74 import FROZEN

from luces75 import sample as sensors

ROOT = HOME / "parejas"
VARIANTS = ("original", "rebote", "debil")


def prepare(args):
    group, name, seed = args
    target = ROOT / f"{seed}.json"
    if target.exists():
        assert read(target)["policy"] == sha(FROZEN)
        return
    folder = OLD / group / name
    source = {r["key"]: r for r in read(folder / f"{seed}.json")}
    records = []
    for a in read(OUT / f"{seed}.json"):
        key = a["key"]
        r = source[key]
        assert a["T"] == r["T"] and r["T"] is not None
        for mode in VARIANTS:
            path = (folder / "clips" if mode == "original" else OUT / mode) / (
                key + ".mp4"
            )
            assert sha(path) == (r["sha"] if mode == "original" else a[mode])
            z = model().analizar(path)
            x = sensors(z, path)
            if x is not None:
                np.save(ROOT / f"{mode}-{key}.npy", x, allow_pickle=False)
            records.append(
                dict(
                    key=key,
                    seed=seed,
                    T=r["T"],
                    start=r["start"],
                    mode=mode,
                    q=z["quality74"],
                    x=z["profile74"],
                    event=z["event"],
                )
            )
    save(target, dict(policy=sha(FROZEN), rows=records))


def compare():
    import torch
    from politica75 import decide, verify

    from inferir75 import load
    from perfiles75 import signatures

    verify()
    rows = [r for _, _, seed in sample() for r in read(ROOT / f"{seed}.json")["rows"]]
    assert len(rows) == 384
    data = np.stack(
        [
            np.load(ROOT / (r["mode"] + "-" + r["key"] + ".npy"), allow_pickle=False)
            for r in rows
            if r["x"]
        ]
    )
    torch.set_num_threads(2)
    it = iter(signatures(load(), data, 32))
    for r in rows:
        d = next(it) if r["x"] else None
        e = decide(r["event"], r["q"], r["x"], d)[0]
        r["74"] = score(r, r["event"])
        r["75"] = score(r, e)
        r["signal"] = d["t"] + r["q"]["start"] - r["start"] if d else None

    def summary(a, b):
        delta = [
            abs(x - y)
            for x, y in zip(a, b, strict=True)
            if x is not None and y is not None
        ]
        return dict(
            pairs=len(a),
            both=len(delta),
            lost=sum(x is not None and y is None for x, y in zip(a, b)),
            gained=sum(x is None and y is not None for x, y in zip(a, b)),
            median=float(np.median(delta)) if delta else None,
            average=float(np.mean(delta)) if delta else None,
            over=sum(x >= 0.5 for x in delta),
        )

    reports = {}
    for mode in VARIANTS[1:]:
        reports[mode] = {}
        for k in ("74", "75", "signal"):

            def times(m):
                return [
                    r[k] if k == "signal" else r[k]["seconds"]
                    for r in rows
                    if r["mode"] == m
                ]

            reports[mode][k] = summary(times("original"), times(mode))
    print(reports, flush=True)
    save(
        HERE / "Pares.json",
        dict(
            summary=reports,
            extraFP=[r["key"] for r in rows if r["75"]["fp"] and not r["74"]["fp"]],
        ),
    )


if __name__ == "__main__":
    if "--comparar" in sys.argv:
        compare()
    else:
        ROOT.mkdir(exist_ok=True)
        with ProcessPoolExecutor(int(os.getenv("WORKERS", "2"))) as pool:
            for i, _ in enumerate(pool.map(prepare, sample()), 1):
                if i % 8 == 0:
                    print(i, flush=True)

"""Falsación del reloj propuesto por la revisión. No se reaprende ninguna regla."""

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from evaluar61 import score

from banco67 import ROOT, save
from relevo67 import POLICY, apply, extract, proposals, read, reader, source


def offset(delta):
    a = read(ROOT / "ajuste.json")
    ref = read(ROOT / "ajuste-base.json")
    x = extract("ajuste", shift=delta)
    output = proposals(x, reader())
    rule = read(POLICY)["rule"]
    block = []
    losses = 0
    for r, e, p in zip(a, ref, output, strict=True):
        if e["event"]:
            continue
        if p is None:
            losses += 1
            continue
        event = apply(None, p, rule)
        if event:
            block.append(score(r, event))
    result = dict(
        shift=delta,
        absent=losses,
        added=len(block),
        newFP=sum(b["fp"] for b in block),
        early=sum(b["early"] for b in block),
        hits=sum(b["hit"] for b in block),
    )
    print(result, flush=True)
    return result


def origin(name):
    rows = read(ROOT / f"{name}.json")
    items = source(name)
    base = read(ROOT / f"{name}-base.json")
    controls = [
        (r, v["observation"])
        for r, v, b in zip(rows, items, base, strict=True)
        if r["T"] is None and b["event"] is None
    ]
    err = np.asarray([p["start"] - r["start"] for r, p in controls if p is not None])
    return dict(
        eligible=len(controls),
        observed=len(err),
        meanAbsolute=float(np.abs(err).mean()),
        p95=float(np.percentile(abs(err), 95)),
        maximum=float(np.max(abs(err))),
        late055=int((err >= 0.55).sum()),
    )


if __name__ == "__main__":
    for name in sys.argv[1:]:
        r = origin(name)
        if name == "ajuste":
            with ProcessPoolExecutor(6) as pool:
                delta = [-1.0, -0.55, -0.30, -0.10, -r["maximum"], r["maximum"], 0.10, 0.30, 0.55, 1.0]
                r["tests"] = list(pool.map(offset, delta))
        save(ROOT / (name + "-ancla.json"), r)

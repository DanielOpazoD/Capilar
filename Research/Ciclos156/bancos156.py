"""Desarrollo hasta 143, auditoría 149 previa y tres exámenes nuevos."""

import numpy as np
import bancos144 as previous
import campo156
from bancos144 import (
    read,
    write as write,
    sha as sha,
    load_np,
    motor,
    datos114,
    legacy as legacy,
    summarize as summarize,
    policy142 as policy142,
    source as source,
    PAST,
)

ROOT, CACHE = campo156.ROOT, campo156.CACHE
NEW = ["161", "deriva161", "estres161"]
names = dict(zip(NEW, ["161", "deriva", "estres"]))


def folder(k):
    return CACHE / "cache" / str(k)


def policy148():
    return read(previous.ROOT / "r147/Politica.json")


def stack157():
    arr = [load_np(folder(k) / "157.npz") for k in PAST]
    return {k: np.concatenate([a[k] for a in arr]) for k in arr[0]}


def films(k):
    assert k in NEW
    rr, x, v, old = campo156.profiles(names[k])
    anchors = motor.run(85, motor.observations(rr, old, v, old))[0]
    raw = []
    for r in rr:
        if r["idx"] is None:
            r["anchor"] = r["origin"]
            continue
        r["anchor"] = anchors[r["idx"]]
        with np.load(CACHE / names[k] / "raw" / (r["key"] + ".npz")) as f:
            raw.append(f["x"])
    return rr, motor.observations(rr, x, v, old), datos114.saturation(np.stack(raw))


def policy154():
    return read(ROOT.parent / "Ciclos150/r153/Politica.json")

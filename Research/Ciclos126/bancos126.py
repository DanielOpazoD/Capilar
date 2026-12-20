"""Compatibilidad con el lector 124 congelado y las imágenes de los nuevos bancos."""

import numpy as np
import torch
import campo126
import bancos120 as prior
from bancos120 import load_np, read, write, sha, earlier, motor, datos114
from lector123 import predict_stage
from pesos122 import load as nets122
from inferir122 import infer as infer122
from functools import lru_cache

ROOT = campo126.ROOT
CACHE = campo126.CACHE
FIT = prior.FIT
CAL = prior.CAL
DEV = prior.DEV + prior.NEW
PAST = FIT + CAL + DEV
NEW = ["131", "deriva131", "estres131"]
names = dict(zip(NEW, ["131", "deriva", "estres"]))


def folder(k):
    return CACHE / "cache" / str(k)


def source(k):
    return folder(k) if k in NEW else prior.folder(k)


def films(k):
    assert k in NEW
    name = names[k]
    rr, x, v, old = campo126.profiles(name)
    anchors = motor.run(85, motor.observations(rr, old, v, old))[0]
    raw = []
    for r in rr:
        if r["idx"] is not None:
            r["anchor"] = anchors[r["idx"]]
            with np.load(CACHE / name / "raw" / (r["key"] + ".npz")) as f:
                raw.append(f["x"])
        else:
            r["anchor"] = r["origin"]
    return rr, motor.observations(rr, x, v, old), datos114.saturation(np.stack(raw))


def inputs(rr):
    return tuple(
        [[r[j] for r in rr] for j in ["origin", "anchor", "prev"]]
        + [np.array([r["onset"] for r in rr])]
    )


@lru_cache
def old_policy():
    return read(prior.ROOT / "r124/Politica.json")


def historical(k):
    assert k in PAST
    loc = source(k)
    rr = read(loc / "rows.json")
    valid = [r for r in rr if r["idx"] is not None]
    p = load_np(loc / "prev.npz")
    u = load_np(loc / "122.npz")
    z = predict_stage(*inputs(valid), p, u, old_policy())
    for i, r in enumerate(valid):
        assert i == r["idx"]
        r["candidate"] = z[0][i]
    if k in prior.NEW:
        tag = {"125": "", "deriva125": "Deriva", "estres125": "Estres"}[k]
        ref = [
            r
            for r in read(prior.ROOT / "r125" / f"Lecturas{tag}.json")
            if r["idx"] is not None
        ]
        assert len(valid) == len(ref)
        for r, q in zip(valid, ref):
            assert r["key"] == q["key"] and r["candidate"] == q["event"]
    return valid, p, u, z


def joined(keys, with128=False):
    rows = []
    old = []
    color = []
    more = []
    group = []
    for j, k in enumerate(keys):
        rr, p, u, _ = historical(k)
        rows.extend(rr)
        old.append(p)
        color.append(u)
        group.extend([j] * len(rr))
        if with128:
            more.append(load_np(folder(k) / "128.npz"))

    def merger(d):
        return {i: np.concatenate([v[i] for v in d]) for i in d[0]}

    assert len(rows) == len(set(r["key"] for r in rows))
    return (
        rows,
        merger(old),
        merger(color),
        merger(more) if with128 else None,
        np.array(group),
    )

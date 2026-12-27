"""Observaciones compartidas por ambos motores. Los dos lectores reciben un único perfil."""

import json
from functools import lru_cache

import numpy as np
import torch
from banco82 import CAL, TRAIN, HOME, compact
from datos81 import oldvote, prior, load80, unpack
from inferir81 import load as load81, predict as predict81
from politica81 import decide as old_decide, policy as policy81
from selector81 import votes as old_features, weights as w81
from tejido81 import physical

TEST = {"prueba": range(3690001, 3690061), "testigo": range(3691001, 3691061)}


def raw(groups):
    rr, xs = [], []
    for g, seeds in groups.items():
        for s in seeds:
            for j, r in enumerate(json.loads((HOME / g / f"{s}.json").read_text())):
                assert r["seed"] == s and r["index82"] == j and s not in TRAIN
                with np.load(HOME / "raw" / (r["key"] + ".npz")) as z:
                    assert z["digest"].item() == r["sha"]
                    e = dict(zip(("t90", "onset", "at"), z["event"].tolist())) or None
                    a = {
                        k: r[k] for k in ("key", "seed", "T", "start", "glove", "mode")
                    }
                    a.update(
                        group=g,
                        arm=g,
                        slot=j,
                        prior=e,
                        onset=float(z["start"]),
                        camera=r["camera81"],
                        idx=None,
                    )
                    if z["x"].size:
                        a["idx"] = len(xs)
                        xs.append(z["x"])
                    rr.append(a)
    return rr, np.stack(xs)


def to81(rr, x, z, p, e):
    phys = physical(x)
    old = old_features(z, p, e, phys, w81())
    for r in rr:
        i = r["idx"]
        if i is not None:
            r["base"] = old_decide(r["base"], r["onset"], old[i], policy81())[0]
    return x, z, old, phys


def from_video(rr, full):
    z = oldvote(previous()[0], full)
    for r, b in zip(rr, prior(rr, z)):
        r["base"] = b
    x = compact(full)
    return to81(rr, x, z, *predict81(previous()[1], x))


@lru_cache
def previous():
    return load80(), load81()


def cache(name, rr, tensors):
    (HOME / (name + ".json")).write_text(json.dumps(rr, allow_nan=False))
    np.savez(
        HOME / (name + ".npz"),
        x=tensors[0],
        z=tensors[1],
        old=tensors[2],
        phys=tensors[3],
    )
    print(name, len(rr), len(tensors[0]), flush=True)


def get(name):
    rr = json.loads((HOME / (name + ".json")).read_text())
    with np.load(HOME / (name + ".npz")) as f:
        x, z, old, phys = [f[k] for k in ("x", "z", "old", "phys")]
    return rr, x, z, old, phys


def development():
    records, batches = [], []
    for tag in ("desarrollo", "ampliado", "examen81"):
        rr, x, z, p, e = unpack(tag)
        batches.append(to81(rr, x, z, p, e))
        records.extend(rr)
    rr, full = raw({"ajuste": CAL})
    batches.append(from_video(rr, full))
    records.extend(rr)
    i = 0
    for r in records:
        if r["idx"] is not None:
            r["idx"] = i
            i += 1
    combined = [np.concatenate(t) for t in zip(*batches)]
    assert i == len(combined[0])
    assert not {r["seed"] for r in records} & (set(TRAIN) | set().union(*TEST.values()))
    cache("dev82", records, combined)


if __name__ == "__main__":
    import sys

    torch.set_num_threads(3)
    if "--dev" in sys.argv:
        development()
    if "--test" in sys.argv:
        from sellar82 import verify

        verify()
        rows, full = raw(TEST)
        cache("test82", rows, from_video(rows, full))

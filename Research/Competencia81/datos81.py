"""Lectura MP4 compartida. El sello protege el acceso a los conjuntos de prueba."""

import json

import numpy as np
from capas80 import appearance, features
from concordancia import agree
from experto80 import confidence, votes, weights
from inferir80 import load as load80
from inferir80 import predict as predict80

from banco81 import HOME, OLD, compact
from inferir81 import device, load, predict, torch

DEV = ("examen", "replica", "confirmA", "confirmB", "ajuste", "optica", "luzlenta")
TEST = ("prueba", "testigo", "inversion")


def read(groups):
    if set(groups) & set(TEST):
        from sellar81 import verify

        verify()
    records = []
    xs = []
    for g in groups:
        source = HOME if g in TEST or g in ("ajuste", "escuelaA", "escuelaB") else OLD
        for r in json.loads((source / (g + ".json")).read_text()):
            if g in ("examen", "replica") and r.get("paired"):
                continue
            with np.load(source / "raw" / (r["key"] + ".npz")) as d:
                assert r["sha"] == d["digest"].item()
                e = dict(zip(("t90", "onset", "at"), d["event"].tolist())) or None
                a = {k: r[k] for k in ("key", "seed", "T", "start", "glove", "mode")}
                a.update(
                    group=g,
                    prior=e,
                    onset=float(d["start"]),
                    idx=None,
                    camera=r.get("camera81"),
                    tissue=r.get("tissue81"),
                    exposure=r.get("exposure81"),
                )
                if d["x"].size:
                    a["idx"] = len(xs)
                    xs.append(d["x"])
                records.append(a)
    assert len(set(r["key"] for r in records)) == len(records)
    return records, np.stack(xs)


def oldvote(nets, x):
    p = predict80(nets, x)
    v = votes(*features(p, appearance(x)), weights())
    sc, ok = confidence(v)
    return np.column_stack([v[:, 0], sc, ok, v[:, 10], v[:, 4:9], v[:, 9], v[:, 11]])


def prior(records, z):
    out = []
    for r in records:
        i = r["idx"]
        out.append(agree(r["prior"], r["onset"], z[i, :4] if i is not None else None))
    return out


def prepare(groups, name):
    records, x = read(groups)
    z = oldvote(load80(device()), x)
    base = prior(records, z)
    for r, e in zip(records, base):
        r["base"] = e
    (HOME / (name + ".json")).write_text(json.dumps(records, allow_nan=False))
    np.savez(HOME / (name + ".npz"), x=compact(x), z=z)
    print(name, len(records), len(x), flush=True)


def infer(name):
    with np.load(HOME / (name + ".npz")) as f:
        x = f["x"]
    p, e = predict(load(device()), x)
    np.savez(HOME / (name + "-net.npz"), p=p, e=e)
    print(name, p.shape, e.shape, flush=True)


def unpack(name):
    rr = json.loads((HOME / (name + ".json")).read_text())
    with np.load(HOME / (name + ".npz")) as f:
        x, z = f["x"], f["z"]
    with np.load(HOME / (name + "-net.npz")) as f:
        p, e = f["p"], f["e"]
    return rr, x, z, p, e


if __name__ == "__main__":
    import sys

    torch.set_num_threads(3)
    if "--dev" in sys.argv:
        prepare(DEV, "desarrollo")
    elif "--red" in sys.argv:
        infer("desarrollo")
    elif "--test" in sys.argv:
        prepare(TEST, "examen81")
        infer("examen81")

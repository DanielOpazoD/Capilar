"""Extraer perfiles de etapas previas. Las referencias simuladas sólo se leen al evaluar."""

from pathlib import Path
import numpy as np
import torch
import campo108, campo114, campo120, datos114, motor, motor108
from datos114 import read, write, sha
from motor114 import policy
from politica import stages, common
from redlocal import load as models116
from r114.cruce import evidence

ROOT = Path(__file__).resolve().parent
CACHE = campo120.CACHE
FIT = list(range(96, 108))
CAL = [109, 110, 111, 113, "estres", "deriva"]
DEV = ["119", "119d", "119e"]
NEW = ["125", "deriva125", "estres125"]
names = dict(zip(DEV + NEW, ["119", "deriva", "estres", "125", "deriva", "estres"]))


def module(k):
    return campo120 if k in NEW else campo114 if k in DEV else campo108


def oracle(k, rr):
    return module(k).truth(names.get(k, k), [r for r in rr if r["idx"] is not None])


def folder(k):
    return CACHE / "cache" / str(k)


def profiles(k):
    if k in NEW or k in DEV:
        src = module(k)
        name = names[k]
        rr, x, v, old = src.profiles(name)
        ref = motor.run(85, motor.observations(rr, old, v, old))[0]
        for r in rr:
            r["anchor"] = ref[r["idx"]] if r["idx"] is not None else r["origin"]
        a = motor.observations(rr, x, v, old)
        raw = []
        for r in rr:
            if r["idx"] is None:
                continue
            with np.load(src.CACHE / name / "raw" / (r["key"] + ".npz")) as z:
                raw.append(z["x"])
        return rr, a, datos114.saturation(np.stack(raw))
    rr, a = motor108.dataset(k)
    c = datos114.CACHE / "cache" / str(k)
    with np.load(c / "common.npz") as f:
        assert np.array_equal(f["v"], a.v)
        return rr, a, f["sat"]


def load_np(p):
    with np.load(p, allow_pickle=False) as f:
        return dict(f)


def earlier(a, sat, k=None):
    u = {"common": common(a.v, sat, a.x)}
    historical = k in FIT + CAL
    if historical:
        c = datos114.CACHE / "cache" / str(k)
        for j in (110, 111):
            u[j] = load_np(c / f"{j}.npz")
        graph = [r["graph"] for r in read(c / "rows.json") if r["idx"] is not None]
    else:
        for j in (110, 111):
            u[j] = datos114.deep(j, a)
        graph = u[110].pop("events")
    z = motor108.predict(models116(), a.x)
    u[116] = datos114.short(z, a)
    events, why, pred = stages(a.origin, a.anchor, graph, a.start, u, policy())
    extra = {f"p{j}": v for j, v in pred.items()}
    extra.update(v=a.v, sat=sat)
    for j in [110, 111, 116]:
        for code, v in u[j].items():
            if v.ndim == 1 or code in ["curve", "deficit"]:
                extra[f"n{j}_{code}"] = v
    return graph, events["event"], extra, z[2].mean(1)


def save(k):
    loc = folder(k)
    loc.mkdir(parents=True, exist_ok=True)
    rr, a, sat = profiles(k)
    if k in FIT + CAL:
        assert [r["key"] for r in rr] == [
            r["key"] for r in read(datos114.CACHE / "cache" / str(k) / "rows.json")
        ]
    np.save(loc / "x.npy", a.x)
    graph, ev, info, color = earlier(a, sat, k)
    for r in rr:
        i = r["idx"]
        r["graph"] = graph[i] if i is not None else r["origin"]
        r["prev"] = ev[i] if i is not None else r["origin"]
    if k in DEV:
        tag = {"119": "", "119d": "Deriva", "119e": "Estres"}[k]
        ref = read(ROOT.parent / "Ciclos114/r119" / f"Lecturas{tag}.json")
        assert len(rr) == len(ref)
        for a1, b in zip(rr, ref):
            assert a1["key"] == b["key"] and bool(a1["prev"]) == bool(b["event"])
            if b["event"]:
                assert abs(b["event"]["t90"] - a1["prev"]["t90"]) < 1e-4
    np.save(loc / "c116.npy", color)
    np.savez(loc / "prev.npz", **info)
    write(loc / "rows.json", rr)
    print(k, len(rr), len(a.x), flush=True)


if __name__ == "__main__":
    import sys

    torch.set_num_threads(1)
    for k in (
        FIT + CAL + DEV
        if len(sys.argv) == 1
        else [k if k in NEW + DEV or not k.isdigit() else int(k) for k in sys.argv[1:]]
    ):
        if not (folder(k) / "rows.json").exists():
            save(k)

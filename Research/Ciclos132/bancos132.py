"""Lectura del histórico congelado y las nuevas observaciones."""

from functools import lru_cache
import torch, numpy as np
import bancos126 as past
from bancos126 import (
    read,
    write,
    load_np,
    sha,
    earlier,
    infer122,
    nets122,
    motor,
    datos114,
    predict_stage,
    old_policy,
)
from inferir128 import infer as infer128, load as nets128
from motor129 import run as run130
import campo132

ROOT, CACHE = campo132.ROOT, campo132.CACHE
FIT, CAL, DEV = past.FIT, past.CAL, past.DEV + past.NEW
PAST = FIT + CAL + DEV
NEW = ["137", "deriva137", "estres137"]
names = dict(zip(NEW, ["137", "deriva", "estres"]))


def folder(k):
    return CACHE / "cache" / str(k)


def source(k):
    return past.source(k) if k in past.PAST else folder(k)


@lru_cache
def policy130():
    return read(past.ROOT / "r130/Politica.json")


def films(k):
    assert k in NEW
    name = names[k]
    rr, x, v, old = campo132.profiles(name)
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


def prepare131(k):
    assert k in past.NEW
    dest = folder(k)
    dest.mkdir(exist_ok=True, parents=True)
    rr, a, sat = past.films(k)
    _, baseline, p, _ = earlier(a, sat)
    u = infer122(nets122(), a.x)
    for r in rr:
        r["prev"] = baseline[r["idx"]] if r["idx"] is not None else r["origin"]
    np.save(dest / "x.npy", a.x)
    np.savez(dest / "prev.npz", **p)
    np.savez(dest / "122.npz", **u)
    write(dest / "rows.json", rr)
    print(k, len(a.x), flush=True)


def historical(k):
    assert k in PAST
    loc = source(k)
    rr = [r for r in read(loc / "rows.json") if r["idx"] is not None]
    p = load_np(loc / "prev.npz")
    u = load_np(loc / "122.npz")
    w = load_np(past.folder(k) / "128.npz")
    assert len(w["exists"]) == len(rr) and all(i == r["idx"] for i, r in enumerate(rr))
    a, b, e, s = past.inputs(rr)
    return rr, a, b, e, s, p, u, w


def outputs(a, b, e, s, p, u, w):
    ref, _, z, _ = predict_stage(a, b, e, s, p, u, old_policy())
    current, _, mix, g = run130(a, b, s, p, u, w, policy130())
    return ref, current, z["when"], mix[policy130()["clock"]], g


def validate(k, rr, ref, current):
    tag = {"131": "", "deriva131": "Deriva", "estres131": "Estres"}[k]
    data = read(past.ROOT / "r131" / f"Lecturas{tag}.json")
    keep = [r for r in data if r["idx"] is not None]
    assert len(keep) == len(rr)
    for r, q, prev, final in zip(rr, keep, ref, current):
        assert q["key"] == r["key"]
        for a, b in [(q["prev"], prev), (q["event"], final)]:
            assert bool(a) == bool(b) and (not a or abs(a["t90"] - b["t90"]) < 1.0e-4)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for k in past.NEW:
        if not (folder(k) / "rows.json").exists():
            prepare131(k)
        rr, *args = historical(k)
        validate(k, rr, *outputs(*args)[:2])
        print(k, "verificado", flush=True)

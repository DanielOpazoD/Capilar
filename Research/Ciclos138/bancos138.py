"""Datos históricos. Toda la ronda 137 pasa a desarrollo."""

import numpy as np
import torch
import bancos132 as prev
import campo138
from bancos132 import read, write, sha, load_np, motor, datos114, earlier
from bancos132 import infer122, nets122, infer128
from pesos128 import load as nets128
from rasgos133 import features, add134
from puerta135 import calculate, emit
from puerta127 import targets
from functools import lru_cache

ROOT, CACHE = campo138.ROOT, campo138.CACHE
PAST = prev.PAST + prev.NEW
NEW = ["143", "deriva143", "estres143"]
names = dict(zip(NEW, ["143", "deriva", "estres"]))


def folder(k):
    return CACHE / "cache" / str(k)


def source(k):
    if k in prev.PAST:
        return prev.source(k)
    return folder(k)


@lru_cache
def policy136():
    return read(prev.ROOT / "r135/Politica.json")


def films(k):
    assert k in NEW
    rr, x, v, old = campo138.profiles(names[k])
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


def legacy(a, sat):
    _, base, p, _ = earlier(a, sat)
    u = infer122(nets122(), a.x)
    w = infer128(nets128(), a.x)
    return (a.origin, a.anchor, base, a.start, p, u, w)


def summarize(args, v, x):
    origin, anchor, _, start, p, u, w = args
    d, _, prior = features(*args, x)
    d.update(add134(v))
    z = calculate(d, policy136())
    frozen = emit(start, z)
    # Las fechas se almacenan solo para comparar y refinar tras la admisión.
    old = dict(
        anchor=d["b"],
        original=d["a"],
        prior=d["cur"],
        previous=z["accept"],
        clipped=d["clipped"],
        quality=d["quality"],
        consensus=d["vote"],
        support=d["margin"],
        active=d["terminal"],
        priorDates=z["dates"],
        previousDate=z["when"],
        posterior=w["conditionalPDF"],
        density=v["conditionalPDF"],
    )
    return old, prior, frozen


def prepare(k):
    assert k in PAST
    torch.set_num_threads(1)
    loc = folder(k)
    loc.mkdir(exist_ok=True, parents=True)
    v = load_np(prev.folder(k) / "134.npz")
    if k in prev.NEW:
        rr, a, sat = prev.films(k)
        args = legacy(a, sat)
        x = a.x
        np.save(loc / "x.npy", x)
        tag = {"137": "", "deriva137": "Deriva", "estres137": "Estres"}[k]
        ref = read(prev.ROOT / "r137" / f"Lecturas{tag}.json")
        assert [r["key"] for r in rr] == [r["key"] for r in ref]
        rr = [r for r in ref if r["idx"] is not None]
        write(loc / "rows.json", rr)
    else:
        rr, *args = prev.historical(k)
        x = np.load(source(k) / "x.npy")
    old, prior, frozen = summarize(args, v, x)
    if k in prev.NEW:
        for row, b, c in zip(rr, prior, frozen, strict=True):
            for key, event in [("prev", b), ("event", c)]:
                assert bool(row[key]) == bool(event)
                if event:
                    assert abs(row[key]["t90"] - event["t90"]) < 1e-5
    t, ok = targets(rr)
    np.savez(
        loc / "old.npz",
        **old,
        t=t,
        ok=ok,
        hand=np.array([int(r["seed"]) for r in rr]),
        ids=np.array([r["key"] for r in rr]),
    )
    print(k, len(t), flush=True)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(3) as pool:
        list(pool.map(prepare, reversed(PAST)))

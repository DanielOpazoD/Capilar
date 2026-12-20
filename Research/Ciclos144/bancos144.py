"""Desarrollo óptico desde el 96 hasta el 143. Reservar únicamente el 149."""

from functools import lru_cache

import numpy as np
import torch
import bancos138 as previous
import campo144
from bancos138 import (
    read,
    write as write,
    sha as sha,
    load_np,
    motor,
    datos114,
    legacy,
    summarize,
    targets,
)
from confirmar139 import witnesses
from inferir134 import infer as infer134, load as nets134
from inferir140 import infer as infer140

ROOT, CACHE = campo144.ROOT, campo144.CACHE
PAST = previous.PAST + previous.NEW
NEW = ["149", "deriva149", "estres149"]
names = dict(zip(NEW, ["149", "deriva", "estres"]))


def folder(k):
    return CACHE / "cache" / str(k)


def source(k):
    if k in previous.PAST:
        return previous.source(k)
    return folder(k)


@lru_cache
def policy142():
    return read(previous.ROOT / "r141/Politica.json")


def films(k):
    assert k in NEW
    rr, x, v, old = campo144.profiles(names[k])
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


def prepare(k):
    assert k in PAST
    torch.set_num_threads(1)
    dest = folder(k)
    dest.mkdir(exist_ok=True, parents=True)
    if k not in previous.NEW:
        return
    rr, a, sat = previous.films(k)
    x = a.x
    np.save(dest / "x.npy", x)
    v = infer134(nets134(), x)
    old, prior, last = summarize(legacy(a, sat), v, x)
    tag = {"143": "", "deriva143": "Deriva", "estres143": "Estres"}[k]
    ref = read(previous.ROOT / "r143" / f"Lecturas{tag}.json")
    assert [r["key"] for r in rr] == [r["key"] for r in ref]
    rr = [r for r in ref if r["idx"] is not None]
    for row, b, c in zip(rr, prior, last, strict=True):
        for key, event in [("prev", b), ("last", c)]:
            assert bool(row[key]) == bool(event)
            if event:
                assert abs(row[key]["t90"] - event["t90"]) < 1e-5
    t, ok = targets(rr)
    np.savez(
        dest / "old.npz",
        **old,
        t=t,
        ok=ok,
        hand=np.array([int(r["seed"]) for r in rr]),
        ids=np.array([r["key"] for r in rr]),
    )
    np.save(dest / "witness.npy", witnesses(x))
    np.savez(dest / "140.npz", **infer140(x, True, True))
    print(k, len(t), flush=True)


def stack(name):
    items = []
    for j, k in enumerate(PAST):
        path = previous.folder(k) if name != "146" and k in previous.PAST else folder(k)
        a = load_np(path / (name + ".npz"))
        if name == "old":
            a["batch"] = np.full(len(a["t"]), j)
            a["fold"] = np.full(len(a["t"]), (j if j < 18 else 18 + (j - 18) // 3) % 6)
        items.append(a)
    result = {key: np.concatenate([a[key] for a in items]) for key in items[0]}
    if name == "old":
        assert len(set(result["ids"])) == len(result["t"])
        seen = {}
        for seed, fold in zip(result["hand"], result["fold"]):
            assert seen.setdefault(seed, fold) == fold
    return result


def votes():
    from confirmar139 import old_votes

    p = previous.CACHE / "testigos.npy"
    return np.concatenate(
        [np.load(p) if p.exists() else old_votes()]
        + [np.load(folder(k) / "witness.npy") for k in previous.NEW]
    )


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(2) as pool:
        list(pool.map(prepare, reversed(PAST)))
    print(len(stack("old")["t"]))

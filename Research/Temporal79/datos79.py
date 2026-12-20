import numpy as np
import json
from unittest.mock import patch
import referencia78 as ref
from inferir79 import HOME, HERE, load, device, predict, sha
from perfiles79 import features, clocks

TRAIN = ref.TRAIN
DEV = ref.CAL
CAL = ("ciega78",)
EXAM = "replica78"
PAST = TRAIN + DEV + CAL


def records(g):
    if g == EXAM:
        with patch.object(ref, "EXAM", EXAM):
            return ref.get(g)
    return ref.get(g)


def aligned(g, m):
    rows = {r["key"]: r for r in records(g)}
    sel = [rows[k] for k in m["key"]]
    assert len(sel) == sum(r["q"] is not None for r in rows.values())
    assert all(
        r["q"]["start"] == s and bool(r["z"]) == h
        for r, s, h in zip(sel, m["start"], m["had74"], strict=True)
    )
    return sel


def prepare(groups, proxy=False):
    from inferir78 import HOME as oldroot

    assert not proxy or EXAM not in groups
    models = None if proxy else load(device())
    for g in groups:
        m = ref.entrada(g)
        x = m["x"]
        if proxy:
            with np.load(oldroot / f"{g}-78.npz") as d:
                p = d["p"]
        else:
            p = predict(models, x)
        a = features(x, p)
        assert np.isfinite(a).all()
        path = HOME / (("proxy-" if proxy else "") + g + ".npz")
        np.savez(path, x=a, p=p, key=m["key"])
        print("Observaciones", g, len(x), flush=True)


def bank(groups, proxy=False):
    rows = []
    a = []
    p = []
    for g in groups:
        with np.load(HOME / (("proxy-" if proxy else "") + g + ".npz")) as f:
            x = ref.entrada(g)
            assert np.array_equal(f["key"], x["key"])
            rows.extend(aligned(g, x))
            a.append(f["x"])
            p.append(f["p"])
    return rows, np.vstack(a), np.vstack(p)


if __name__ == "__main__":
    import sys

    prepare(PAST, "--proxy" in sys.argv)

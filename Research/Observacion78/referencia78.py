"""Reproducir exactamente el motor conservador de 77 y preservar su primera emisión."""

import json
import numpy as np
import torch
from rasgos77 import aligned, batch, records
import inferir77
from modelo77 import outputs
from politica77 import candidate, revise
from inferir78 import HOME, HERE, device

TRAIN = ("prueba76", "replica76", "extra76")
CAL = ("ciega77", "replica77")
EXAM = "ciega78"


def test_baseline():
    import banco78, archivo76, evaluar76, evaluar77

    evaluar77.verify()
    with banco78.registrar(EXAM):
        rows = evaluar76.evaluate(EXAM)
        x = archivo76.sensors(EXAM)
    assert len(rows) == 2240
    old = aligned(rows)
    p = inferir77.predict(inferir77.load(device()), x)
    for i in range(2):
        a = np.vstack(
            [
                batch(old[j : j + 256], x[j : j + 256], p[j : j + 256] if i else None)
                for j in range(0, len(x), 256)
            ]
        )
        np.save(HOME / f"{EXAM}.{i}.npy", outputs(old, a, bool(i)))
    (HOME / (EXAM + ".json")).write_text(json.dumps(rows, allow_nan=False))


def previous(rows, raw, a, b):
    policy = json.loads((HERE.parent / "Frontera77" / "Politica.json").read_text())
    for r, c, p in zip(aligned(rows), a, b, strict=True):
        v = candidate(r, c, p)
        r["prior"] = r["new"] or revise(None, r["q"], v, policy)
    for r in rows:
        r.setdefault("prior", r["new"])
    return rows


def get(g):
    if g == EXAM:
        rows = json.loads((HOME / (g + ".json")).read_text())
        root = HOME
    else:
        assert g in TRAIN + CAL
        rows = records(g)
        root = HOME.parent / "r77" / "datos"
    return previous(rows, None, *[np.load(root / f"{g}.{i}.npy") for i in range(2)])


def entrada(g):
    with np.load(HOME / "entrada" / f"{g}.npz", allow_pickle=False) as v:
        return {k: v[k] for k in v.files}


def match(g, m):
    rows = {r["key"]: r for r in get(g)}
    subset = [rows[k] for k in m["key"]]
    assert len(subset) == sum(r["q"] is not None for r in rows.values())
    assert all(
        r["q"]["start"] == s and bool(r["z"]) == bool(h)
        for r, s, h in zip(subset, m["start"], m["had74"], strict=True)
    )
    return subset


if __name__ == "__main__":
    torch.set_num_threads(2)
    test_baseline()

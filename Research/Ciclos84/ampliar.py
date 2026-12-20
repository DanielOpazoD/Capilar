"""Añadir solo películas de 83 ya publicadas, separando por mano."""

from datos import CACHE, ROOT, OLD, read, write, sha, scene
from banco import parts, load
from datos import targets
import numpy as np


def labels(rr):
    y = targets(rr)
    groups = {"brusca": 1, "suave": 1, "activo": 2, "nulo": 3, "optico": 4, "brillo": 4}
    a = [0 if r["T"] else groups[r["mode"]] for r in rr if r["idx"] is not None]
    return np.column_stack([y[:, :2], a]).astype("f")


def build(k):
    rr, x, _, _ = load("dev")
    y = labels(rr)
    split = parts(rr)
    with np.load(OLD / "Lecturas.npz") as f:
        add = scene(f["x"], f["out"], None)
    new = [
        dict(r, anchor=r["event"])
        for r in read(ROOT.parent / "Optica83/Lecturas.json")
        if r["idx"] is not None
    ]
    assert len(add) == len(new) and all(i == r["idx"] for i, r in enumerate(new))
    assert not {r["seed"] for r in new} & {r["seed"] for r in rr}
    x = np.concatenate([x, add])
    y = np.concatenate([y, labels(new)])
    split = np.concatenate([split, [int(r["seed"] % 7 == 0) for r in new]])
    out = {}
    card = {}
    for j, name in enumerate(["entrena", "verifica"]):
        idx = split == j
        out[name + "_x"] = x[idx].astype("f")
        out[name + "_label"] = y[idx]
        card[name] = dict(
            profiles=int(idx.sum()),
            hands=len({r["seed"] for r, k in zip(rr + new, idx) if k}),
            classes=np.bincount(y[idx, 2].astype(int)).tolist(),
        )
    assert all(np.isfinite(a).all() for a in out.values())
    p = CACHE / str(k) / f"banco{k}.npz"
    np.savez_compressed(p, **out)
    card.update(shape=list(x.shape[1:]), sha=sha(p))
    write(ROOT / f"r{k}/Banco.json", card)
    print(card)


if __name__ == "__main__":
    import sys

    build(int(sys.argv[1]))

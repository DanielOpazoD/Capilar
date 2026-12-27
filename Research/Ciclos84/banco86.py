from datos import CACHE, ROOT, OLD, read, write, sha, scene
from banco import parts, load
from ampliar import labels
from espacial import expand
import numpy as np


def build(k):
    rr, x, v, rgb = load("dev")
    y = labels(rr)
    split = parts(rr)
    with np.load(OLD / "Lecturas.npz") as f:
        add = scene(f["x"], f["out"], None)
        rgb = np.concatenate([rgb, f["x"]])
    new = [
        dict(r, anchor=r["event"])
        for r in read(ROOT.parent / "Optica83/Lecturas.json")
        if r["idx"] is not None
    ]
    assert len(add) == len(new) and all(i == r["idx"] for i, r in enumerate(new))
    assert not {r["seed"] for r in new} & {r["seed"] for r in rr}
    x = expand(np.concatenate([x, add]), rgb)
    with np.load(OLD / "referencia.npz") as f:
        curves = dict(zip(f["keys"].astype(str), f["d"]))
    d = np.stack([curves[r["key"]] for r in new])
    y = np.column_stack(
        [
            np.concatenate([y, labels(new)]),
            np.concatenate([np.full((len(rr), 38), -9, "f"), d]),
        ]
    )
    split = np.concatenate([split, [int(r["seed"] % 7 == 0) for r in new]])
    out = {}
    card = {}
    for j, name in enumerate(["entrena", "verifica"]):
        idx = split == j
        out[name + "_x"] = x[idx].astype("f")
        out[name + "_label"] = y[idx].astype("f")
        card[name] = dict(
            profiles=int(idx.sum()),
            hands=len({r["seed"] for r, q in zip(rr + new, idx) if q}),
            curves=int((y[idx, 3] > -8).sum()),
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

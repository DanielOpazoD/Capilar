"""Partición por mano y control de entradas. No importa la simulación del examen."""

import numpy as np
from datos import CACHE, ROOT, read, targets, write, sha


def load(source):
    folder = CACHE / str(source)
    rr = read(folder / "registros.json")
    rows = [r for r in rr if r["idx"] is not None]
    assert all(r["idx"] == i for i, r in enumerate(rows))
    with np.load(folder / "perfiles.npz") as f:
        return rows, f["x"], f["v"], f["rgb"]


def parts(rows):
    seed = np.array([r["seed"] for r in rows])
    assert ((seed >= 3630000) & (seed < 3720000)).all()
    return np.where(seed >= 3690000, 2, np.where(seed % 7 == 0, 1, 0))


def make(k):
    where = CACHE / str(k)
    path = ROOT / ("r" + str(k))
    path.mkdir(exist_ok=True)
    rows, x, v, rgb = load("dev")
    y = targets(rows)
    split = parts(rows)
    out = {}
    card = {}
    for j, g in enumerate(("entrena", "verifica", "calibra")):
        use = split == j
        group = y[use]
        card[g] = dict(
            profiles=int(use.sum()),
            hands=len(set(r["seed"] for i, r in enumerate(rows) if use[i])),
            cross=int(group[:, 0].sum()),
        )
        if j == 2:
            continue
        out[g + "_x"] = x[use].astype("f")
        out[g + "_label"] = group[:, :2].astype("f")
    assert all(np.isfinite(z).all() for z in out.values())
    dest = where / ("banco%d.npz" % k)
    np.savez_compressed(dest, **out)
    card.update(shape=list(x.shape[1:]), sha=sha(dest))
    write(path / "Banco.json", card)
    print(card)


if __name__ == "__main__":
    import sys

    make(int(sys.argv[1]))

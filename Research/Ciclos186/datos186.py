"""Construye perfiles sin metadatos y empareja exclusivamente controles de la misma intervención."""

from pathlib import Path
import numpy as np
from datos174 import read, write

ROOT = Path(__file__).resolve().parent
BUILD = ROOT.parents[1] / "build"
W = BUILD / "ciclos186"
A = BUILD / "ciclos180"
OLD = ROOT.parent / "Ciclos180"
DEV = (149, 155, 161, 167)


def transform(x):
    zones = x[:, :, :169].reshape(-1, 38, 13, 13)
    # atlas181: E[(verde-rojo residual) * (coordenada - centro de zona)].
    return (
        np.concatenate(
            (
                x[:, :, 169:183],
                zones[:, :, :, :4].reshape(-1, 38, 52),
                zones[:, :, :, 9:11].reshape(-1, 38, 26),
            ),
            axis=2,
        )
        .clip(-8, 8)
        .astype("f")
    )


def create(k):
    with np.load(A / f"celdas{k}.npz") as a:
        y = a["y"].copy()
        y[:, 2] = -1
        keys = a["keys"]
        index = {key: i for i, key in enumerate(keys)}
        # Las parejas con intervenciones emparejadas provienen solo de deriva y estrés.
        for bank in ("deriva", "estres"):
            rows = read(BUILD / f"ciclos{k - 5}" / bank / "registros.json")
            for p, n in zip(rows[::2], rows[1::2]):
                assert (
                    p["seed"] == n["seed"]
                    and p["slot"] + 1 == n["slot"]
                    and n["T"] is None
                    and p["T"] is not None
                )
                i, j = index.get(p["key"]), index.get(n["key"])
                if i is not None and j is not None:
                    assert y[i, 0] == 1 and y[j, 0] == 0
                    y[i, 2] = j
        x = transform(a["x"])
        np.savez(W / f"z{k}.npz", x=x, keys=keys, seed=a["seed"], y=y)


def build():
    matrix = {}
    report = {}
    hands = set()
    for name, ks in (("entrena", [125, 131, 137]), ("verifica", [143])):
        xs = []
        ys = []
        for k in ks:
            create(k)
            with np.load(W / f"z{k}.npz") as f:
                these = set(f["seed"])
                assert hands.isdisjoint(these)
                hands.update(these)
                x, y = f["x"], f["y"]
                pair = y[:, 2] >= 0
                y[pair, 2] += sum(map(len, xs))
                xs.append(x)
                ys.append(y)
                report[k] = dict(
                    profiles=len(y),
                    pairs=int(pair.sum()),
                    hands=len(these),
                    positive=int(y[:, 0].sum()),
                )
        matrix[name + "_x"] = np.concatenate(xs)
        matrix[name + "_label"] = np.concatenate(ys)
    np.savez(W / "banco189.npz", **matrix)
    write(ROOT / "Banco189.json", report)
    print(report)


if __name__ == "__main__":
    build()

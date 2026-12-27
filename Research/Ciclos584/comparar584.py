"""Ejecutar el lector anterior sin modificar sus umbrales, sus fuentes ni sus pesos."""

import sys

import arbol579
import numpy as np
from contraste581 import build
from decision579 import combine, decide
from decision582 import select
from inferir577 import predict_pair

from banco584 import WORK


def baseline(x, z):
    # Evaluar RGB idénticos una sola vez. La caché se indexa por bytes, nunca por familia.
    from hashlib import sha256

    ids = {}
    index = []
    for a, b in zip(x, z):
        key = sha256(a.tobytes() + b.tobytes()).digest()
        index.append(ids.setdefault(key, len(ids)))
    pick = np.unique(index, return_index=True)[1]
    states = []
    for i, data in enumerate((x[pick], z[pick])):
        q = arbol579.assess(data)
        net = decide(predict_pair(data, i), q, i)
        s = build(
            data, q, q["valid"] & np.isfinite(data).all((1, 2)) & (net["rank"] > 0.50)
        )
        v = select(s, q, net, i)
        states.append(v)
    same = (z[pick, :81] == x[pick]).all((1, 2)) & np.isfinite(z[pick]).all((1, 2))
    d, c = combine(states[0], states[1], same)
    return d[index], c[index]


if __name__ == "__main__":
    for name in sys.argv[1:]:
        with np.load(WORK / f"{name}_x.npz") as f:
            t, c = baseline(f["x"], f["largo"])
        np.savez(WORK / f"{name}_base.npz", c582=t, conf582=c)
        print(name, len(t), flush=True)

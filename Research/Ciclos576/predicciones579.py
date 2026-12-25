"""Persistir resultados intermedios sin abrir ninguna referencia."""

import sys

import numpy as np

from arbol579 import assess
from fisica578 import estimar
from observacion576 import WORK


def prepare(name):
    with np.load(WORK / f"{name}_x.npz") as f:
        a = f["x"]
        np.save(WORK / f"{name}_fis.npy", estimar(a))
        for i, tag in enumerate(("x", "largo")):
            if tag in f:
                q = assess(f[tag])
                np.savez(WORK / f"{name}_{i}experto.npz", **q)
                print(name, tag, len(a), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        prepare(name)

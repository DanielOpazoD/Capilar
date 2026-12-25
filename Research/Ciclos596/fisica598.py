"""Contraste entre el ajuste temporal por color y los relojes neuronales."""

import sys

import numpy as np
from decision593 import direction
from espectro592 import physical

from banco596 import WORK


def optics(x):
    q = physical(x)
    q["drift"] = direction(x)
    q["valid"] = np.isfinite(x).all((1, 2)) & np.any(x != 0, (1, 2))
    return q


if __name__ == "__main__":
    for name in sys.argv[1:]:
        with np.load(WORK / f"{name}.npz") as f:
            q = optics(f["x"])
        np.savez(WORK / f"{name}_fis.npz", **q)
        print(name, flush=True)

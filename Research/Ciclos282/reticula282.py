"""Puente a los perfiles de cada cohorte. Sin desenlaces."""

import numpy as np
import reticula276 as earlier
from rutas282 import T

ARCHIVE = earlier.ARCHIVE + earlier.TRIAL + [earlier.EXTRA]
TRIAL = ["P173", "Pderiva", "Pestres"]
EXTRA = "Restres"


def matrix(name):
    if name in TRIAL + [EXTRA]:
        return T / "entradas"
    if name in ARCHIVE:
        return earlier.matrix(name)
    raise ValueError(name)


def raw(name):
    if name in TRIAL + [EXTRA]:
        return np.load(T / "raw" / (name + ".npy"), mmap_mode="r")
    return earlier.raw(name)

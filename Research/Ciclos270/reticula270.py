"""Puente a los perfiles de cada cohorte. Sin desenlaces."""

import numpy as np
import reticula264 as earlier
from rutas270 import T

ARCHIVE = earlier.ARCHIVE + earlier.TRIAL + [earlier.EXTRA]
TRIAL = ["L173", "Lderiva", "Lestres"]
EXTRA = "Mestres"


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

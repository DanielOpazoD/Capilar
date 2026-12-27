"""Puente a los perfiles de cada cohorte. Sin desenlaces."""

import numpy as np
import reticula270 as earlier
from rutas276 import T

ARCHIVE = earlier.ARCHIVE + earlier.TRIAL + [earlier.EXTRA]
TRIAL = ["N173", "Nderiva", "Nestres"]
EXTRA = "Oestres"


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

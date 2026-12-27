"""Confirmación direccional del contraste antes de rescatar una abstención."""

import numpy as np

from decision626 import read as first
from fusion625 import estimate

MODES = ("626S", "628A", "628B", "629")


def read(a, f, mode):
    if mode not in MODES:
        raise ValueError("Modo de confirmación desconocido")
    base = first(a, f, "626S")
    if mode == "626S":
        return base
    d, r = estimate(a, f)
    # La proyección observada centro-anillo y la reconstrucción de tejido
    # deben estar del lado inicial del reposo y haber superado el 90 %.
    direct = a["prior"]
    tissue = f["remain"]
    possible = (
        ~np.isfinite(a["b"])
        & a["v"]
        & f["ok"]
        & np.isfinite(a["clock"])
        & (d > 0)
        & (d <= 7.9)
        & (direct > 0)
        & (direct < 0.1)
        & (tissue > 0)
        & (tissue < 0.1)
        & (r > 2.4)
        & (f["worst"] > 2)
    )
    vote = np.minimum(f["score"], f["worst"] + 1.5)
    if mode == "628A":
        evidence = r + 0.25 * vote
        eligible = (evidence > 5.3) & (abs(direct - tissue) < 0.02)
    elif mode == "628B":
        evidence = r + 0.30 * vote - 0.4 * f["spread"] - 0.1 * a["spread"]
        eligible = evidence > 4.6
    else:
        # Las dos generaciones puntúan si el cambio de luz está ocultando
        # una recuperación parcial. Descontar también el desacuerdo entre réplicas.
        evidence = (
            r
            + 0.25 * vote
            - 0.45 * f["spread"]
            - 0.14 * a["spread"]
            - 0.13 * f["mixed"]
            - 0.07 * a["oldMixed"]
        )
        eligible = evidence > 5.6
    return np.where(possible & eligible & np.isfinite(evidence), d, base)

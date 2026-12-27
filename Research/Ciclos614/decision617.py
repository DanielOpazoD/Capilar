"""Reglas congeladas. Se aplican por toma y sin acceso a la referencia."""

import numpy as np
from decision611 import decide

from combinar616 import combine

MODES = ("618", "617T", "617S", "617B")


def read(t, s, v, o, n, mode="618"):
    if mode not in MODES:
        raise ValueError("Regla de lectura desconocida")
    accepted = np.isfinite(decide(t, s, v, o, "612R"))
    d, r = combine(t, s, o, n)
    valid = v & (t > 0) & (t <= 8) & (d > 0) & (d <= 8) & np.isfinite(r)
    if mode == "617T":
        return np.where(valid & accepted, d, np.nan)
    keep = accepted & (r >= -0.85)
    if mode != "617S":
        # Una corrección temporal aislada nunca concede permiso de lectura.
        # Exigir dos estimaciones próximas al retorno, además de relojes próximos.
        stable = (
            (abs(n["residual"]) < 0.025)
            & (abs(o["residual"] - 1) < 0.025)
            & (abs(n["t"] - d) < 0.24)
            & (abs(o["time"] - d) < 0.32)
            & (d < 7.85)
        )
        if mode == "618":
            extra = (r > 3.5) & (n["worst"] > 5)
        else:
            extra = (r > 2) & (n["worst"] > 0)
        keep |= ~accepted & stable & extra
    return np.where(valid & keep, d, np.nan)

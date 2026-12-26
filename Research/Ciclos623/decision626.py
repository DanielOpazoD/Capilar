"""Reglas fijas para una sola toma. No requieren conocer el escenario de cámara."""

import numpy as np

from fusion625 import estimate

MODES = ("627", "626R", "626S", "626T", "626B")


def read(a, f, mode="627"):
    if mode not in MODES:
        raise ValueError("Regla desconocida")
    d, r = estimate(a, f)
    valid = (
        a["v"]
        & f["ok"]
        & np.isfinite(a["clock"])
        & np.isfinite(r)
        & (d > 0)
        & (d <= 8)
    )
    original = np.isfinite(a["b"])
    keep = original if mode == "626T" else original & (r >= -0.5)
    # El voto más optimista no puede compensar un disenso grande.
    combined = r + 0.25 * np.minimum(f["score"], f["worst"] + 1.5)
    rescue = (combined >= 5.25) & (r >= 3) & (f["worst"] >= 3)
    if mode == "626R":
        rescue &= (combined >= 5.6) & (f["dt"] <= 0.08) & (abs(f["t"] - d) <= 0.12)
    elif mode == "626B":
        rescue = (r >= 2) & (f["worst"] >= 1)
    elif mode in ("626S", "626T"):
        rescue = np.zeros_like(valid)
    return np.where(valid & (keep | (~original & rescue)), d, np.nan)

"""La cifra adicional debe sobrevivir al cambio de la referencia espacial del color."""

import numpy as np

from decision556 import decide
from dinamica554 import indicators
from inferir556 import predict


def uncompensate(z):
    out = z.copy()
    zones = out[:, :, :81].reshape(len(z), z.shape[1], 9, 9)
    drift = out[:, :, 81:84] * (22.0 / 10.0)
    # En el extractor se divide por un soporte mínimo de 0,06. Invertir también ese factor.
    mass = zones[:, :, :, 5]
    alpha = np.minimum(mass / 0.06, 1.0)
    zones[:, :, :, :3] += drift[:, :, None, :] * alpha[:, :, :, None]
    zones[:, :, :, 3] = zones[:, :, :, 2] - zones[:, :, :, 1]
    out[:, :, 81:84] = 0.0
    return out.clip(-6.0, 6.0)


def dual(z, anchor, meta, base):
    ev = indicators(z, anchor, meta, predict(z))
    a = decide(ev, base, "corto")
    raw = uncompensate(z)
    v = indicators(raw, anchor, meta, predict(raw))
    b = decide(v, base, "corto")
    stable = b["passed"] & (abs(a["raw"] - b["raw"]) < 0.15 * a["raw"])
    t = np.where(np.isfinite(base[:, 0]) | stable, a["pred"], np.nan)
    return dict(
        old=base[:, 0],
        original=a["pred"],
        robust=t,
        score=a["score"],
        rawScore=b["score"],
        direct=b["raw"],
        end=ev["end"],
        stable=stable,
    )

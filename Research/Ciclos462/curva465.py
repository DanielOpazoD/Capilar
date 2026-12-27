"""Reloj auxiliar. Ajuste a déficit relativo visible, sin inferir un cruce por sí solo."""

from functools import lru_cache
import numpy as np


@lru_cache
def templates():
    # Todas las formas tienen residuo 0,1 a tiempo adimensional 1.
    t = np.arange(0.5, 10, 0.5)
    grid = np.arange(1.5, 10.01, 0.1)
    z = t[None, :] / grid[:, None]
    y = []
    for h in np.arange(1.4, 4.01, 0.2):
        y.append(1 / (1 + 9 * z**h))
    for fast in (3.0, 4.0, 5.0, 7.0, 10.0, 15.0):
        for slow in (0.7, 1.0, 1.3, 1.6, 1.9, 2.2):
            w = (np.exp(-slow) - 0.1) / (np.exp(-slow) - np.exp(-fast))
            y.append(w * np.exp(-fast * z) + (1 - w) * np.exp(-slow * z))
    y = np.concatenate(y)
    return y / y[:, 0:1], np.tile(grid, len(y) // len(grid))


def fit(rest):
    missing = dict(t=None, sd=None, err=None)
    if rest["score"] is None or len(rest["curve"]) != 19:
        return missing
    x = np.array(rest["curve"], dtype=float)
    ok = np.isfinite(x)
    if not ok[0] or ok.sum() < 13 or ok[-4:].sum() < 2:
        return missing
    bank, grid = templates()
    e = abs(bank[:, ok] - x[ok])
    # Menor dependencia del primer segundo de desoclusión. Pérdida robusta.
    d = np.minimum(e, 0.12)
    w = np.clip(1.2 - x[ok], 0.25, 1.1)
    q = ((d * d + 0.24 * (e - d)) * w).sum(1) / w.sum()
    # Los candidatos próximos al mínimo permiten detectar desajuste de forma.
    scale = np.clip(q.min(), 0.0001, 0.003)
    weights = np.exp(-2 * (q - q.min()) / scale)
    weights /= weights.sum()
    t = weights @ grid
    return dict(
        t=float(t),
        sd=float(np.sqrt(weights @ ((grid - t) ** 2))),
        err=float(np.sqrt(q.min())),
    )

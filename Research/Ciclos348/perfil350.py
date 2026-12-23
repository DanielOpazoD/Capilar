"""Perfil del error de un ajuste con amplitudes positivas libres y origen fijo."""

from functools import lru_cache

import numpy as np
from tejido343 import GRID


@lru_cache
def templates():
    t = GRID[None, :] / GRID[:, None]
    fs = [10 ** (-(t**p)) for p in (0.72, 1, 1.35, 1.8, 2.4, 3.2, 4.4)]
    fs.extend([1 / (1 + 9 * t**p) for p in (1.6, 2, 2.5, 3, 3.6, 4.5)])
    raw = np.stack(fs, axis=1)
    return (raw / np.linalg.norm(raw, axis=-1, keepdims=True)).astype("f")


def profile(signal):
    # Perfil E(T) por mínimos cuadrados, una amplitud por zona y una familia común.
    # Las curvas unitarias permiten eliminar las 13 amplitudes por proyección.
    f = templates()
    u = np.asarray(signal, dtype="f")
    assert u.ndim == 3 and u.shape[1:] == (38, 13)
    power = np.square(u).sum((1, 2))
    projections = f.reshape(-1, 38) @ u
    hit = (np.maximum(projections, 0) ** 2).sum(2)
    residual = np.clip(1 - hit / np.maximum(power[:, None], 1e-7), 0, 1)
    best = residual.reshape(len(u), len(GRID), -1).min(2)
    z = best - best.min(1, keepdims=True)
    return best, z


def augment(shape):
    out = shape.copy()
    err = []
    for i in range(0, len(shape), 96):
        best, gap = profile(shape[i : i + 96, :, :13])
        out[i : i + 96, :, 29] = np.log1p(50 * gap)
        out[i : i + 96, :, 30] = np.log1p(10 * best)
        out[i : i + 96, :, 31] = np.gradient(best, axis=1)
        err.append(best)
    curve = np.concatenate(err)
    return out, curve


def channels(z, name):
    if name == "lineal":
        return z["linear"]
    if name == "fisica":
        return augment(z["shape"])[0]
    return z["plain" if name == "directa" else "shape"]

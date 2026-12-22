"""Explicaciones competidoras con el mismo sesgo admisible a 9,9 segundos."""

import numpy as np
from functools import lru_cache


@lru_cache(None)
def library():
    axis = 0.5 + 0.25 * np.arange(38)
    t, b = np.meshgrid(
        np.arange(4.25, 10.76, 0.125),
        np.array([0.72, 0.85, 1.0, 1.15, 1.35, 1.55, 1.8, 2.1]),
    )
    t = t.ravel()
    base = 10 ** (-((axis[None, :] / t[:, None]) ** b.reshape(-1, 1)))
    stopped = np.vstack([np.maximum(base, k) for k in [0.10005, 0.11, 0.14, 0.18]])
    curves = np.vstack([base, stopped])
    # Error absoluto común con incertidumbre de escala y deriva. El nivel
    # final se predice, no se asigna por la última muestra disponible.
    cov = (
        0.032**2 * 0.80 ** abs(np.subtract.outer(np.arange(38), np.arange(38)))
        + 0.018**2
    )
    cov += np.outer(axis, axis) * (0.02 / 10) ** 2
    cov += np.diag((0.01 + 0.09 * np.exp(-axis / 1.6)) ** 2)
    norm = np.linalg.inv(np.linalg.cholesky(cov)).T
    return t, curves @ norm, norm


def contrast(residual):
    t, templates, norm = library()
    x = residual @ norm
    a = np.sum(x * x, 1)[:, None]
    c = np.sum(templates * templates, 1)[None, :]
    b = x @ templates.T
    weight = (b / c).clip(0.6, 1.4)
    # Reloj de forma con amplitud libre y reloj de nivel con amplitud fija.
    shape = a - 2 * b * weight + c * weight**2
    fixed = a - 2 * b + c
    candidate = t < 8

    def compare(loss):
        ordinary = loss[:, : len(t)]
        best = ordinary[:, candidate].min(1)
        halt = loss[:, len(t) :].min(1)
        later = ordinary[:, ~candidate].min(1)
        return t[ordinary.argmin(1)], halt - best, later - best

    return np.column_stack([*compare(fixed), *compare(shape)])

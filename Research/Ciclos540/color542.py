"""Predicción acotada de R/G desde B/G y el color de la falange, sin datos futuros."""

import numpy as np


def design(a):
    z = np.log(a[:, :, :99].reshape(*a.shape[:2], 33, 3).clip(8))
    b, g, r = z.transpose(3, 0, 1, 2)
    u = b - g
    shaft = (r - g)[:, :, 25:].mean(2, keepdims=True)
    rel = g - g[:, :, 25:].mean(2, keepdims=True)
    v = u - u[:, :, 25:].mean(2, keepdims=True)
    return np.stack(
        [np.ones_like(g), u, u**2, rel, v, np.broadcast_to(shaft, u.shape), v * rel], -1
    ), r - g


def learn(x):
    a, b = design(x[:, ::6])
    use = x[:, ::6, 99:132] > 0.98
    z = a[use].astype(float)
    return np.linalg.solve(z.T @ z + np.eye(z.shape[1]) * 4, z.T @ b[use])


def reconstruct(x, w):
    a, _ = design(x)
    raw = x[:, :, :99].reshape(*x.shape[:2], 33, 3)
    pred = raw[:, :, :, 1] * np.exp((a @ w.astype("f")).clip(-0.1, 0.95))
    return np.where(
        (raw[:, :, :, 2] > 244) & (x[:, :, 99:132] < 0.80),
        np.maximum(pred, raw[:, :, :, 2]).clip(0, 335),
        raw[:, :, :, 2],
    ).astype("f")


def challenge(x, w):
    # Aumento de exposición conocido únicamente para construir un control con referencia disponible.
    y = x.copy()
    raw = y[:, :, :99].reshape(*y.shape[:2], 33, 3)
    source = raw.copy() * 1.35
    raw[:] = source.clip(0, 255)
    y[:, :, 99:132] = raw.max(-1) < 250
    pred = reconstruct(y, w)
    mask = (
        (x[:, :, 99:132] > 0.98)
        & (source[:, :, :, 2] > 255)
        & (source[:, :, :, :2].max(-1) < 244)
    )
    return dict(
        n=int(mask.sum()),
        clipped=float((source[:, :, :, 2] - raw[:, :, :, 2])[mask].mean()),
        restored=float(np.abs(pred - source[:, :, :, 2])[mask].mean()),
    )

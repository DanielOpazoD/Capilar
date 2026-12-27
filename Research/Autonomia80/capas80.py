"""Relojes y contrastes para una toma sin emparejar."""

import numpy as np
from rasgos77 import describe

from red80 import GRID as XY


def physical(x):
    rgb = x[..., :3].astype("f")
    rgb = rgb[:, 1:] - rgb[:, :1]
    core = rgb[:, :, :127]
    rim = rgb[:, :, 127:135].mean(2, keepdims=True)
    shaft = rgb[:, :, 135:].mean(2, keepdims=True)
    radius = np.linalg.norm(XY, axis=1)
    result = [
        x[:, 1:, :127, 3].mean((1, 2), dtype="f"),
        np.mean(x[:, 1:, :127, :3] > 244, axis=(1, 2, 3)),
    ]
    for a in (core - shaft, core - rim):
        initial = a[:, :4].mean(1, keepdims=True)
        norm = (initial**2).sum(-1)
        residual = (a * initial).sum(-1) / (norm + 16)
        power = np.sqrt(norm.mean((1, 2)))
        noise = np.std(np.diff(a, axis=1), axis=(1, 2, 3))
        result.extend([power, noise, power / (noise + 0.1)])
        for u in (residual[:, :, radius <= 0.85], residual[:, :, radius > 0.85]):
            v = np.median(u, 2)
            tail = v[:, -5:]
            result.extend(
                [
                    v.min(1),
                    tail.mean(1),
                    tail.std(1),
                    tail.mean(1) - v[:, -10:-5].mean(1),
                    np.diff(v, axis=1).std(1),
                    np.std(u[:, -5:], (1, 2)),
                    np.mean(u[:, -5:] < 0.1, (1, 2)),
                ]
            )
            for i in (4, 8, 12, 16, 20, 24, 28, 32):
                result.append(v[:, i : i + 4].mean(1))
    return np.column_stack(result)


def features(p, physical):
    families = p.reshape(len(p), 2, 9, 39)
    pooled = p.mean(1)
    a = describe(pooled)
    values = describe(p.reshape(-1, 39)).reshape(len(p), 18, -1)
    medians = np.median(values[:, :, 1], 1)
    spread = np.std(values[:, :, 1], 1)
    # Inputs for admission and clock correction. Never expose simulation metadata.
    series = [a, np.median(values, 1), np.std(values, 1), physical]
    for f in (
        families[:, 0],
        families[:, 1],
        families[:, :, :4],
        families[:, :, 4:8],
        families[:, :, 8],
    ):
        series.append(describe(f.reshape(len(p), -1, 39).mean(1)))
    series.append(pooled[:, :38])
    x = np.column_stack(series)
    assert np.isfinite(x).all()
    return x, np.stack(
        [a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5], medians, spread], axis=1
    )


def appearance(x):
    return np.vstack([physical(x[j : j + 100]) for j in range(0, len(x), 100)])

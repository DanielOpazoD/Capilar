"""Ensayo de inversión óptica de tres rampas y tres pulsos. No necesita gemelo ni tipo de ataque."""

import numpy as np
from sensibilidad74 import alter

from inferir75 import predict
from perfiles75 import GRID, summarize


def pulse(xs, peak, width):
    a = xs.astype("f")
    y = a.copy()
    u = np.maximum(0, (GRID - peak + width) / width)
    f = u * u * np.exp(2 * (1 - u))
    spatial = np.r_[np.ones(5), np.full(8, 0.65)]
    delta = 2.5 * f[None, :, None] * spatial[None, None, :]
    y[..., 1] += delta
    y[..., 10] += delta
    y[..., 18] += 240 * np.log(
        (y[..., 1] + a[..., 13] + 14).clip(1) / (a[..., 1] + a[..., 13] + 14).clip(1)
    )
    return y


def trial(models, xs):
    if not len(xs):
        return []
    inputs = [alter(xs, b, e, 0.10) for b, e in ((0.75, 3.0), (2.75, 5.85), (5.5, 8.8))]
    inputs.extend(pulse(xs, c, w) for c, w in ((2.75, 1.75), (5.25, 2.25), (8.5, 2.5)))
    x = np.concatenate(inputs)
    out = [[] for _ in xs]
    raw = np.concatenate([predict(models, x[i : i + 48]) for i in range(0, len(x), 48)])
    for j, v in enumerate(raw):
        a = summarize(v)
        out[j % len(xs)].append({k: a[k] for k in ("t", "vote", "upper", "spread")})
    return out


def robust(d, results):
    return len(results) == 6 and all(
        v["vote"] >= 1.15 and v["upper"] < 0.095 and abs(v["t"] - d["t"]) < 0.5
        for v in results
    )

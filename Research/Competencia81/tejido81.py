"""Ajuste óptico complementario sobre el mismo perfil, sin metadatos de simulación."""

from functools import lru_cache

import numpy as np

GRID = 0.50 + 0.25 * np.arange(38)


@lru_cache
def templates():
    # Approximate families of monotone, biphasic and paused trajectories.
    times = np.arange(1.10, 11.96, 0.15)
    curves = []
    for delay in (0.08, 0.36):
        s = np.maximum(0, GRID[None] - delay) / (times[:, None] - delay)
        for power in (0.85, 1.15, 1.55, 2.0):
            curves.append(10.0 ** (-(s**power)))
            w = s * 1.33
            curves.append(10.0 ** (-((w - np.clip(w - 0.43, 0, 0.33)) ** power)))
        # Normalize biexponential at t=T.
        curves.append(0.6 * 10.0 ** (-s / 0.42) + 0.4 * 10.0 ** (-s / 1.63))
    a = np.stack(curves).reshape(-1, 38)
    # Distinct high and low optical gains. Concavity shifts the apparent 10% residual.
    a = np.concatenate([a, a * (1.52 / (1 + 0.52 * a))])
    t = np.tile(times, 2 * len(curves))
    models = [a[t <= 9.75], a[t > 9.75]] + [
        np.maximum(a[t <= 9.75], k) for k in (0.106, 0.145, 0.20)
    ]

    # A plateau is not allowed to change the baseline without penalty.
    def embed(u):
        return np.concatenate([u, 0.50 * np.diff(u, axis=1)], axis=1)

    curves = embed(np.concatenate(models)).astype("f")
    return curves, np.sum(curves**2, 1), len(models[0]), t[t <= 9.75]


def fit(signal):
    curves, power, n, t = templates()
    v = np.concatenate([signal, 0.50 * np.diff(signal, axis=1)], axis=1).astype("f")
    dot = (v @ curves.T).clip(min=0)
    rss = (v * v).sum(1, keepdims=True) - dot**2 / power
    rss = rss.clip(min=0)
    ia = rss[:, :n].argmin(1)
    a = rss[np.arange(len(v)), ia]
    b = rss[:, n:].min(1)
    amp = dot[np.arange(len(v)), ia] / power[ia]
    noise = np.maximum(0.7, np.std(np.diff(signal, axis=1), 1) * 0.50)
    # Scale by estimated variation; the margin is a score, not a likelihood ratio.
    margin = (b - a) / (noise**2 + 1.0)
    posterior = np.exp(-0.5 * (rss[:, :n] - a[:, None]) / (noise[:, None] ** 2 + 1))
    posterior /= posterior.sum(1, keepdims=True)
    mean = posterior @ t
    sd = np.sqrt((posterior * (t - mean[:, None]) ** 2).sum(1))
    rms = np.sqrt(a / 38)
    return np.column_stack(
        [
            mean,
            t[ia],
            sd,
            margin,
            amp,
            rms,
            noise,
            amp / (rms + 1),
            signal[:, -4:].mean(1),
            signal[:, -4:].std(1),
        ]
    )


def channels(x):
    rgb = x[:, :, :, :3].astype("f")
    out = []
    for y in (rgb, (rgb / 155.0) ** 1.85 * (155.0 / 1.85)):
        diff = y[:, 1:] - y[:, :1]
        a = diff[:, :, :13] - diff[:, :, 14:]
        r, g, b = np.moveaxis(a, -1, 0)
        for u in (g - r, g - 0.5 * (b + r)):
            out.append(np.quantile(u, 0.42, axis=2))
    return np.stack(out, 1)


def physical(x):
    a = channels(x)
    v = np.concatenate(
        [fit(a[i : i + 120].reshape(-1, 38)) for i in range(0, len(x), 120)]
    )
    return v.reshape(len(x), 4, -1)

"""Pruebas de ambigüedad óptica temprana. Usan solo las observaciones del video en cuestión."""

import numpy as np

from evidencia74 import GRID, aggregate
from inferir74 import predict


def alter(data, begin, end, fraction=0.12):
    a = np.asarray(data, dtype="f")
    # Ventanas a 0,50, 0,75 y 1 s. Contraste con la falange en la misma película.
    initial = np.median((a[:, :3, :, :3] - a[:, :3, :, 6:9]).mean(1), axis=1).clip(
        -24, 24
    )[:, None, None, :]
    u = np.clip((GRID - begin) / (end - begin), 0, 1)
    ramp = (u * u * (3 - 2 * u))[None, :, None, None]
    spatial = np.r_[np.ones(5), np.full(8, 0.60)][None, None, :, None]
    delta = ramp * initial * fraction * spatial
    d = a.copy()
    for i in (0, 9):
        d[..., i : i + 3] += delta
    baseline = a[..., 12:15] + 14
    offset = 240 * np.log(
        (d[..., :3] + baseline).clip(1) / (a[..., :3] + baseline).clip(1)
    )
    d[..., 18:20] += offset[..., 1:] - offset[..., :1]
    return d


def analyze(nets, xs):
    if not len(xs):
        return []
    times = [(0.75, 3.0), (2.0, 5.5)]
    a = np.concatenate([alter(xs, b, e) for b, e in times])
    v = predict(nets, a)
    cases = [[] for _ in xs]
    for i, p in enumerate(v):
        families = aggregate(p)
        med = np.median(families, 0)
        cases[i % len(xs)].append(
            dict(
                t=float(0.6 * med[1] + 0.4 * med[2]),
                vote=float(0.6 * med[0] + 0.4 * min(families[:, 0])),
                upper=float(med[3] + med[5]),
                width=float(med[6]),
            )
        )
    return cases

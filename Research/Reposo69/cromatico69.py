"""Testigo de color independiente del clasificador. Se calcula en la película observada."""

import numpy as np


def signals(obs):
    rgb = obs["rgb"].astype(float)
    ref = obs["ref"][:, None].astype(float)
    log = 100.0 * np.log((rgb + 9) / (ref + 9))
    chrom = log[..., 1] - log[..., 0]
    direct = chrom[:, :, :13].mean(2)
    proximal = chrom[:, :, 21:36].mean(2)
    green = (rgb - ref)[:, :, :13, 1].mean(2)
    corrected = obs["clean"][..., :13, 1].mean(2)
    return np.stack((green, direct, direct - proximal, corrected), -1)


def witness(obs):
    u = signals(obs)
    start = u[:, 1:4].mean(1)
    end = u[:, -9:].mean(1)
    noise = u[:, -9:].std(1)
    return [
        dict(initial=a.tolist(), end=b.tolist(), noise=c.tolist())
        for a, b, c in zip(start, end, noise, strict=True)
    ]


def consistent(w):
    # Prueba del retorno al entorno del reposo, independiente de la estimación del T90.
    a, b, c = (np.array(w[k]) for k in ("initial", "end", "noise"))
    if min(a[1:3]) < 2.0:
        return False
    if max(abs(b[1:3]) / a[1:3]) > 0.25 or c[0] > 2.0 or max(c[1:3]) > 1.15:
        return False
    return True

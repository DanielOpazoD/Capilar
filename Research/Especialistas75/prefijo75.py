"""Congelar el pronóstico temprano antes de buscar el primer paso observado."""

from functools import lru_cache

import numpy as np
import torch

from cinetica75 import GRID, load, optics


@lru_cache
def trained():
    return load()


def stages(a):
    d, forecast, vote, rate = a.astype(float).T
    # Primer prefijo suficientemente informativo. El pronóstico NO usa la hora
    # del paso, el resto de la película ni ningún dato del simulador.
    z = np.flatnonzero((d <= 0.32) & (d >= 0.16) & (vote < 0) & (GRID >= 0.75))
    stop = np.flatnonzero((d <= 0.1) & (vote >= 0))
    result = dict(
        at=None,
        prediction=None,
        observed=None,
        velocity=None,
        prior=None,
        remain=float(np.mean(d[-4:])),
        vote=float(vote[-1]),
    )
    if len(z):
        k = int(z[0])
        early = np.arange(max(k - 2, 0), k + 1)
        result.update(at=GRID[k], prediction=float(np.median(forecast[early])))
    if len(stop) and stop[0] > 0:
        j = int(stop[0])
        u = np.clip((d[j - 1] - 0.1) / max(1.0e-6, d[j - 1] - d[j]), 0, 1)

        # Tasa relativa medida a lo largo de 0,75 s tras estabilizar el eje.
        def speed(i):
            m = max(0, i - 3)
            return float(
                np.log(max(d[m], 0.035) / max(d[i], 0.035))
                / max(0.25, GRID[i] - GRID[m])
            )

        result.update(
            observed=GRID[j - 1] + 0.25 * u,
            velocity=speed(j),
            prior=speed(max(0, j - 3)),
            fall=rate[j],
        )
    return result


@torch.inference_mode()
def profiles(xs):
    out = []
    for i in range(0, len(xs), 192):
        y = trained()(torch.from_numpy(optics(xs[i : i + 192]))).numpy()
        assert np.isfinite(y).all()
        out.extend(stages(a) for a in y)
    return out

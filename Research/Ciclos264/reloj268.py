"""Corregir el reloj con el residuo observado alrededor de la fecha propuesta."""

import numpy as np
from reloj260 import transform, paired_fit
from cola266 import signals


def features(a, obs):
    z = signals(obs)
    y = np.median(z, 2)
    spread = np.median(abs(z - y[:, :, None]), 2)
    t = a["t"]
    times = np.arange(38) * 0.25 + 0.5
    seq = [
        t,
        np.tanh((t - 5) / 1.6),
        a["late"],
        (a["post"] - t[:, None]).clip(-1, 1),
        a["trust"],
        a["tree"][:, 0],
        a["sensitive"],
        a["width"],
        a["rg"][:, 5],
        np.diff(y, axis=1).std(1),
        spread.mean(1),
    ]
    # Interpolar con núcleos para no convertir el ruido de la cuadrícula en velocidad.
    for dt in [-3, -2, -1, 0, 1, 2]:
        ds = times[None, :] - (t + dt)[:, None].clip(0.5, 9.75)
        w = np.exp(-0.5 * (ds / 0.42) ** 2)
        w = w / w.sum(1, keepdims=True)
        m = np.einsum("ij,ijk->ik", w, y)
        slope = np.einsum("ij,ijk->ik", w * ds, y - m[:, None])
        seq.extend([m, slope, np.einsum("ij,ijk->ik", w, spread)])
    return np.column_stack(seq)


def fit(x, a, train, pairs, penalty, weight, broad):
    t = a["t"]
    y = a["target"]
    mask = np.isfinite(y) & (a["late"] > 0.5) & train & (t > 4)
    if not broad:
        mask &= a["admitted"]
    return paired_fit(x, y, t, mask, pairs, penalty, weight)


def adjust(a, obs, model):
    return transform(features(a, obs), [model[f"arr_{k}"] for k in range(3)])


def calibrate(x, a, pairs, penalty, weight, broad):
    g = a["g"]
    estimate = np.zeros(len(g))
    for k in np.unique(g):
        model = fit(x, a, g != k, pairs, penalty, weight, broad)
        estimate[g == k] = transform(x[g == k], model)
    return estimate

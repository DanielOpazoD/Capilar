"""Competencia entre avance, detención y cruce aún pendiente en una ventana cerrada."""

from functools import lru_cache

import numpy as np
from scipy.special import logsumexp

from camara558 import T


@lru_cache(None)
def library(end):
    # Prototipos continuos, sin índices de mano ni curvas de evaluación.
    clock = np.arange(0.9, 10.01, 0.10)
    axis = T[1 : end + 1]
    rr = np.maximum(0, axis[None, :] - 0.24) / (clock[:, None] - 0.24)
    forms = [1 - 10 ** (-(rr**shape)) for shape in [0.91, 1.12, 1.30, 1.5]]
    for a in [0.4, 0.6]:
        lo, hi = 0.0, 4.0
        for _ in range(35):
            x = (lo + hi) / 2
            if a * np.exp(-3 * x) + (1 - a) * np.exp(-0.72 * x) > 0.1:
                lo = x
            else:
                hi = x
        forms.append(1 - a * np.exp(-3 * x * rr) - (1 - a) * np.exp(-0.72 * x * rr))
    bank = np.concatenate(forms)
    goal = np.tile(clock, len(forms))
    x = np.concatenate([bank, bank.clip(max=0.895), bank.clip(max=0.87)])
    q = x - x.mean(1, keepdims=True)
    norm = np.linalg.norm(q, axis=1).clip(0.01)
    # La hipótesis de detención incluye dos alturas. No se le asigna el doble de peso.
    h = np.repeat([0, 1, 2], len(bank))
    return np.tile(goal, 3), q / norm[:, None], norm, h


def profiles(curve, h):
    """Ajustar nivel y amplitud en la misma ventana. Marginalizar las formas y los tiempos."""
    result = np.zeros((len(h), 10))
    for idx in np.unique(h):
        reach = h == idx
        if idx < 18:
            continue
        t = T[idx]
        y = curve[reach, 1 : idx + 1].astype(float)
        goal, templates, norm, kind = library(idx)
        # Los controles y los cruces tienen el mismo modelo de ruido y la misma amplitud libre.
        center = y - y.mean(1, keepdims=True)
        score = (center @ templates.T).clip(0)
        err = ((center**2).sum(1, keepdims=True) - score**2).clip(0)
        noise = np.median(abs(np.diff(y, 2, axis=1)), 1) * 0.605
        temp = np.maximum(0.016**2, noise**2 + 0.55 * err.min(1) / idx)
        weight = -0.5 * err / temp[:, None] - np.log(np.where(kind == 0, 1, 2))[None, :]
        complete = (kind == 0) & (goal <= t + 0.00001)
        stop = kind != 0
        pending = (kind == 0) & ~complete
        part = weight[:, complete]
        p = np.exp(part - logsumexp(part, axis=1, keepdims=True))
        v = goal[complete]
        moment = p @ v
        spread = np.sqrt((p @ (v**2) - moment**2).clip(0))
        clock = np.take(v, np.argmax(part, axis=1))
        ll = logsumexp(part, axis=1)
        gap = ll - logsumexp(weight[:, stop], axis=1)
        wait = ll - logsumexp(weight[:, pending], axis=1)
        slope = ((score[:, complete] / norm[complete]) * p).sum(1)
        trend = np.polyfit(T[idx - 5 : idx + 1], y[:, -6:].T, 1)[0]
        slope2 = np.polyfit(T[idx - 10 : idx + 1], y[:, -11:].T, 1)[0]
        result[reach] = np.column_stack(
            [
                moment,
                spread,
                clock,
                gap.clip(-25, 25),
                wait.clip(-25, 25),
                slope,
                noise,
                trend,
                slope2,
                np.sqrt(err.min(1) / idx),
            ]
        )
    return result


def dynamics(z, ref, h):
    def hue(a):
        return a[:, :, 2] - a[:, :, 1]

    tissue = z[:, :, 36:39]
    y = hue(tissue) - hue(ref)
    return profiles(y, h), y

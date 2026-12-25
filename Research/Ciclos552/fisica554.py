"""Ajuste de amplitudes locales en un eje temporal común y prueba de sensibilidad a la forma."""

from functools import lru_cache

import numpy as np

from nivel552 import T, regional


@lru_cache(None)
def dictionary(end):
    t = T[3 : end + 1]
    # Muestreo uniforme en log tiempo. La fase inicial queda bajo el operador.
    candidates = np.geomspace(0.46, 12, 65)
    a, b, g = np.meshgrid(candidates, [0.8, 1.0, 1.35, 1.7], [0.0, 0.24], indexing="ij")
    clocks = a.ravel()
    ratio = np.maximum(0, t - g.ravel()[:, None]) / (clocks - g.ravel())[:, None]
    y = 1.0 - 10 ** (-(ratio ** b.ravel()[:, None]))
    v = y - y.mean(1, keepdims=True)
    norm = np.sqrt((v * v).sum(1)).clip(1e-6)
    basis = v / norm[:, None]
    # Predicción del extremo asintótico respecto del nivel medio observado.
    delta = (1.0 - y.mean(1)) / norm
    den = t - t.mean()
    linear = den / np.linalg.norm(den)
    prior = [-0.5 * (np.log(clocks / r) / 0.86) ** 2 for r in [1.3, 3.8]]
    return tuple(x.astype("f") for x in (clocks, basis, linear, delta, *prior))


def profile(y, q, end):
    """Devuelve tiempos, amplitud y discrepancia, sin consultar una sola muestra posterior."""
    # Comparar curvatura con la recta en el mismo intervalo. Cada intercepto y escala son libres.
    n = len(y)
    if end < 10:
        return np.zeros((n, 11), dtype="f")
    y = y[:, 3 : end + 1].copy()
    w = q[:, 3 : end + 1].min(1)
    t = T[3 : end + 1]
    mass = w.sum(1)
    w = w / mass[:, None].clip(0.01)
    a, b, linear, delta, pfast, pslow = dictionary(end)
    center = y.mean(1)
    yc = y - center[:, None]
    raw = (yc**2).sum(1)
    err = (raw * w).sum(1)
    score = (b @ yc).clip(0)
    unexplained = (err[:, None] - (score**2 * w[:, None]).sum(-1)).clip(0)
    linear_error = (err - (((linear @ yc).clip(0) ** 2) * w).sum(1)).clip(0)
    # Pseudo-verosimilitud templada. El ancho de la mezcla no es un IC clínico.
    noise = (np.median(np.abs(np.diff(y, n=2, axis=1)), axis=1) * 0.61).clip(0.008)
    temp = 3.0 * ((noise**2 * w).sum(1) + unexplained.min(1) / len(t)) + 0.002
    logq = -0.5 * unexplained / temp[:, None]

    def posterior(prior):
        z = logq + prior[None]
        prob = np.exp(z - z.max(1, keepdims=True))
        prob /= prob.sum(1, keepdims=True)
        return prob, (prob * a[None]).sum(1)

    fast, tf = posterior(pfast)
    slow, ts = posterior(pslow)
    p = (fast + slow) / 2
    central = (tf + ts) / 2
    cdf = p.cumsum(1)
    lower = a[(cdf >= 0.05).argmax(1)]
    upper = a[(cdf >= 0.95).argmax(1)]
    limit = center + ((p * delta)[:, :, None] * score).sum(1)
    # Cada región conserva su propia amplitud. Acuerdo entre nivel terminal y observación.
    amp = ((limit - y[:, :2].mean(1)) * w).sum(1).clip(0.05)
    resid = ((limit - y[:, -3:].mean(1)) * w).sum(1) / amp
    quality = 1.0 - unexplained.min(1) / err.clip(0.001)
    bend = 1.0 - unexplained.min(1) / linear_error.clip(0.001)
    sensitivity = abs(tf - ts) / central
    narrow = (upper - lower) / (2 * central)
    return np.column_stack(
        [
            central,
            lower,
            upper,
            sensitivity,
            narrow,
            amp,
            resid,
            bend,
            quality,
            (limit * w).sum(1),
            mass,
        ]
    ).astype("f")


def check(y, q, end):
    """Equivalencia práctica de la cola. La dispersión espacial y la temporal cuentan por separado."""
    # No declarar estable la parte de la señal que está oculta o sin amplitud.
    out = np.zeros((len(y), 8), dtype="f")
    if end < 10:
        return out
    start = max(3, np.searchsorted(T, T[end] - 0.8 - 1e-6))
    z = y[:, start : end + 1]
    w = q[:, 3 : end + 1].min(1)
    mass = w.sum(1)
    ok = (w > 0.0).sum(1)
    w = w / mass[:, None].clip(0.01)
    amp = ((z[:, -3:].mean(1) - y[:, 3:5].mean(1)) * w).sum(1).clip(0.05)
    times = T[start : end + 1]
    dt = times - times.mean()
    sxx = (dt**2).sum()
    slopes = (dt @ z) / sxx
    trend = (slopes * w).sum(1)
    scatter = np.sqrt((((slopes - trend[:, None]) ** 2) * w).sum(1))
    actual = (z * w[:, None]).sum(-1)
    residual = actual - actual.mean(1, keepdims=True) - dt * trend[:, None]
    # Estimación agrupada de ruido con cota inferior. Valor heurístico sujeto a calibración.
    se = np.sqrt(np.sum(residual**2, 1) / (sxx * max(1, len(dt) - 2)) + 0.006**2)
    width = 1.645 * np.sqrt(2 * se**2 + scatter**2 / 3)
    equivalent = (
        (abs(trend) + width < 0.04 * amp)
        & (mass > 0.8)
        & (ok >= 4)
        & (amp > 0.18)
        & (np.ptp(times) >= 0.6)
    )
    agree = (w * (abs(slopes) < (0.08 * amp)[:, None])).sum(1)
    far = (y[:, end - 2 : end + 1].mean(1) * w).sum(1)
    return np.column_stack(
        [trend / amp, width / amp, scatter / amp, equivalent, agree, far, amp, ok]
    ).astype("f")


def fit(z):
    a, q = regional(z)
    ends = np.where(z[:, :, -1] > 0.5, np.arange(z.shape[1]), -1).max(1)
    results = np.zeros((len(z), 19), dtype="f")
    for e in np.unique(ends):
        idx = np.where(ends == e)[0]
        for i in range(0, len(idx), 96):
            part = idx[i : i + 96]
            results[part] = np.column_stack(
                [profile(a[part], q[part], int(e)), check(a[part], q[part], int(e))]
            )
    assert np.isfinite(results).all()
    return results

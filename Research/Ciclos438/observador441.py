"""Comparación local sin reloj visible. Solo al localizar el cambio se consultan segundos."""

from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILE = HERE / "Pesos441.npz"
GRID = 0.5 + 0.25 * np.arange(4, 34)


def check(x):
    x = np.asarray(x, float)
    if x.ndim != 3 or x.shape[1:] != (38, 124) or not np.isfinite(x).all():
        raise ValueError("Se esperan 38 ventanas y 124 señales finitas")
    return x


def triplet(a):
    """Tres tramos de igual anchura, antes, durante y después de la imagen candidata."""
    z = (a[:, :-2] + a[:, 1:-1] + a[:, 2:]) / 3
    return z[:, :-6], z[:, 3:-3], z[:, 6:]


def field(signal):
    """Persistencia local del déficit, huella periférica y deriva común."""
    a, b, c = triplet(signal)
    ma, mb, mc = [q.mean(2) for q in (a, b, c)]
    pre, post = a - b, b - c
    rate = pre + post
    swing = np.abs(np.diff(signal, axis=1))
    jitter = sum(swing[:, i : i + 30] for i in range(8)) / 8
    centered = rate - rate.mean(2, keepdims=True)
    radial = b[:, :, :5].mean(2) - b[:, :, 5:].mean(2)
    stationary = ((b <= 0.10) & (c <= 0.10)).mean(2)
    return [
        mb,
        mc,
        ma - mb,
        mb - mc,
        ma + mc - 2 * mb,
        radial,
        b.std(2),
        c.std(2),
        pre.std(2),
        post.std(2),
        stationary,
        (rate > 0).mean(2),
        np.abs(centered).mean(2),
        (rate[:, :, :5].mean(2) - rate[:, :, 5:].mean(2)),
        jitter.mean(2),
        np.maximum(0, jitter - np.abs(rate) / 8).mean(2),
        np.mean(np.abs(rate) / (0.015 + 8 * jitter), 2),
        np.mean(np.abs(b - mb[:, :, None]) * np.abs(centered), 2),
        np.mean((b - mb[:, :, None]) * centered, 2),
    ]


def features(x):
    x = check(x)
    # Referencia mixta y corrección local, cada una por 13 posiciones.
    a = x[:, :, 36:49]
    base = np.maximum(x[:, :4, 80:93].mean(1, keepdims=True), 0.12)
    b = np.clip(x[:, :, 80:93] / base, -2, 3)
    variables = field(a) + field(b)
    # Testigos externos, falange y cambios de tono no alineados con la recuperación.
    ext = x[:, :, 18]
    shaft = x[:, :, 19]
    transverse = x[:, :, 53] - 1.25 * x[:, :, 52]
    for segment in [
        ext,
        shaft,
        ext - shaft,
        transverse,
        x[:, :, 69],
        x[:, :, 70],
        x[:, :, 95],
    ]:
        before, now, after = triplet(segment)
        variables.extend([now, before - now, now - after])
    # Media del pulpejo descontando la referencia exterior cuando está disponible.
    independent = x[:, :, 56:69]
    trust = x[:, :, 69] > 0
    corrected = np.where(trust[:, :, None], independent, x[:, :, 80:93])
    for segment in [
        corrected.mean(2),
        corrected.std(2),
        x[:, :, 72],
        x[:, :, 74],
        x[:, :, 78],
        x[:, :, 79],
    ]:
        before, now, after = triplet(segment)
        variables.extend([now, before - after])
    return np.stack(variables, axis=2).astype("f")


def sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -32, 32)))


def score(x, params):
    z = np.clip((x - params["mu"]) / params["sigma"], -5, 5)

    def layer(i, a, final=False):
        y = a @ params[f"W{i}"].T + params[f"b{i}"]
        return y if final else y * sigmoid(y)

    h = layer(1, layer(0, z))
    # El observador compara cada momento con el conjunto y el tramo final.
    # Media y máximo sobre todo el registro, sin posición absoluta.
    summary = np.concatenate((h.mean(1), h.max(1), h[:, -3:].mean(1)), 1)
    g = layer(2, summary)
    context = np.broadcast_to(g[:, None, :], h.shape)
    local = layer(4, layer(3, np.concatenate((h, context), 2)), True)
    final = layer(5, g, True)
    return sigmoid(
        np.concatenate([np.broadcast_to(final[:, None, :], local.shape), local], 2)
    )


def estimate(seq):
    """Punto de cambio que minimiza la contradicción acumulada a ambos lados."""
    n = len(seq)
    p = seq[:, :, 1]
    # Sumar pérdidas si los cuadros previos aún no cruzan y los siguientes sí.
    cost = np.cumsum(2 * p - 1, axis=1)
    change = np.argmin(np.column_stack((np.zeros(n), cost)), axis=1)
    left = np.maximum(0, change - 1)
    right = np.minimum(len(GRID) - 1, change)
    low = p[np.arange(n), left]
    high = p[np.arange(n), right]
    fraction = (0.5 - low) / np.maximum(high - low, 1.0e-6)
    time = GRID[left] + 0.25 * fraction.clip(0, 1)
    valid = (change > 0) & (change < len(GRID))
    time = np.where(valid, time, 0.0)
    cross = seq[:, -2:, 0].mean(1)
    confidence = cross * np.where(
        valid, (p[:, -3:].mean(1) - p[:, :3].mean(1)).clip(0, 1), 0
    )
    return np.column_stack((cross, time, confidence))


@lru_cache(maxsize=1)
def weights():
    with np.load(FILE, allow_pickle=False) as f:
        return {k: f[k] for k in f}


def output(vals, valid):
    return [
        dict(zip(("cross", "time", "confidence"), row.tolist(), strict=True))
        for row in np.where(valid[:, None], vals, 0.0)
    ]


def predict(x):
    x = check(x)
    if not len(x):
        return []
    valid = np.any(x[:, :, 36:49] != 0, axis=(1, 2))
    return output(estimate(score(features(x), weights())), valid)

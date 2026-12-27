"""Extensión del cambio concordante en 13 zonas y riesgo óptico por toma."""

from functools import lru_cache
from pathlib import Path

import numpy as np

WEIGHTS = Path(__file__).with_name("Pesos433.npz")
REGIONS = (36, 56, 80)
# Las cuatro zonas interiores y las ocho exteriores comparten centro de seguimiento.
EDGES = np.array(
    [(0, k) for k in range(1, 5)]
    + [(1 + i, 5 + 2 * i) for i in range(4)]
    + [(5 + i, 5 + (i + 1) % 8) for i in range(8)]
)


def normalized(x, base):
    """Escala por punto fijada en las cuatro primeras ventanas visibles."""
    signal = x[:, :, base : base + 13]
    initial = np.median(signal[:, :4], axis=1)
    floor = 0.20 if base == 36 else 0.08
    scale = np.maximum(initial, floor)
    rel = signal / scale[:, None, :]
    valid = initial > floor
    if base == 56:
        valid &= (x[:, -6:, 69] > 0).sum(axis=1)[:, None] >= 4
    return np.clip(rel, -2, 4), valid


def area_peak(z, valid):
    """Fracción persistente al final y contraste máximo de un salto en los últimos tres segundos."""
    through = ((z[:, -6:] <= 0.10).sum(axis=1) >= 5) & valid
    peak = np.max(np.abs(np.diff(z[:, -13:], axis=1)) * valid[:, None, :], axis=(1, 2))
    return through.mean(axis=1), peak / (peak + 0.25)


def summarize(z, valid):
    """Señales de apoyo local sostenido, continuidad vecinal y pérdida de textura."""
    src, dest = EDGES.T
    support = valid[:, None, :]
    q = z * support
    out = [valid.mean(axis=1), *area_peak(z, valid)]
    peaks = []
    for start, end in [(0, 14), (14, 26), (26, 38)]:
        segment = q[:, start:end]
        d = np.diff(segment, axis=1)
        mag = np.abs(d)
        center = segment - np.median(segment, axis=2, keepdims=True)
        peaks.extend([mag.max(axis=(1, 2)), np.ptp(segment, axis=1).max(axis=1)])
        out.extend(
            [
                mag.mean(axis=(1, 2)),
                np.median(mag, axis=(1, 2)),
                (mag < 0.002).mean(axis=(1, 2)),
                (mag < 0.01).mean(axis=(1, 2)),
                (mag < 0.025).mean(axis=(1, 2)),
                np.std(segment.mean(axis=2), axis=1),
                np.abs(center).mean(axis=(1, 2)),
                np.abs(np.diff(center, axis=1)).mean(axis=(1, 2)),
                np.median(mag.max(axis=1), axis=1),
                np.mean(np.abs(d.mean(axis=2)), axis=1),
                np.mean(np.abs(np.diff(d, axis=1)), axis=(1, 2)),
                np.mean((d[:, 1:] * d[:, :-1]) < 0, axis=(1, 2)),
            ]
        )
    for stop in (25, 31, 38):
        block = q[:, stop - 6 : stop]
        earlier = q[:, stop - 12 : stop - 6]
        tail = np.median(block, axis=1)
        difference = np.median(earlier, axis=1) - tail
        jitter = np.median(np.abs(block - tail[:, None]), axis=1)
        # Voto escalado por ruido, similar al margen de recuperación de la mediana local.
        soft = np.tanh((0.1 - tail) / (0.025 + jitter)) * valid
        trend = np.tanh(difference / (0.025 + jitter)) * valid
        peaks.extend([difference.max(axis=1), jitter.max(axis=1)])
        out.extend(
            [
                np.median(tail, axis=1),
                np.std(tail, axis=1),
                np.median(jitter, axis=1),
                np.median(difference, axis=1),
                np.std(difference, axis=1),
                soft.mean(axis=1),
                trend.mean(axis=1),
                (soft * trend).mean(axis=1),
                soft[:, :5].mean(axis=1) - soft[:, 5:].mean(axis=1),
                trend[:, :5].mean(axis=1) - trend[:, 5:].mean(axis=1),
            ]
        )
        for cut in (0.05, 0.1, 0.15):
            hit = (block <= cut) & support
            stable = hit.sum(axis=1) >= 5
            adjacent = stable[:, src] & stable[:, dest]
            newly = stable & ((earlier <= cut).sum(axis=1) < 3)
            out.extend(
                [
                    stable.mean(axis=1),
                    adjacent.mean(axis=1),
                    newly.mean(axis=1),
                    hit.mean(axis=(1, 2)) - stable.mean(axis=1),
                ]
            )
    return np.stack(out, axis=1), np.stack(peaks, axis=1)


def features(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 3 or x.shape[1:] != (38, 124) or not np.isfinite(x).all():
        raise ValueError("Se requieren perfiles finitos de forma N × 38 × 124")
    area = []
    peaks = []
    for base in REGIONS:
        z, valid = normalized(x, base)
        a, p = summarize(z, valid)
        area.append(a)
        peaks.append(p)
    return np.concatenate(area, axis=1), np.concatenate(peaks, axis=1)


def basis(x, center, scale):
    z = np.clip((x - center) / scale, -4, 4)
    return np.concatenate([z, np.tanh(z)], axis=1)


def score(x, params):
    center, scale, w = params
    logit = basis(x, center, scale) @ w[1:] + w[0]
    return 1 / (1 + np.exp(-logit.clip(-35, 35)))


@lru_cache(maxsize=1)
def weights():
    with np.load(WEIGHTS, allow_pickle=False) as f:
        return tuple(
            tuple(f[tag + k] for k in ("center", "scale", "weights"))
            for tag in ("cross", "lost")
        )


def results(feat, cross, lost):
    # Sin señal válida no se interpreta el resultado del clasificador.
    return [
        {
            "area": float(v[1]),
            "peak": float(v[2]),
            "cross": float(c) if v[0] > 0 else 0.0,
            "lost": float(l) if v[0] > 0 else 1.0,
        }
        for v, c, l in zip(feat, cross, lost, strict=True)
    ]


def predict(x):
    """Diccionarios de puntuaciones en [0, 1], una salida independiente por video."""
    a, _ = features(x)
    wc, wl = weights()
    return results(a, score(a, wc), score(a, wl))

"""Capilar 175–176. Filtro de importancia secuencial con deriva integrada."""

from functools import lru_cache
from pathlib import Path

import numpy as np

AXIS = np.arange(38) * 0.25 + 0.5
MODEL = Path(__file__).with_name("optica176.npz")


def optics(x):
    """Solo la observación actual y la primera. Sin reloj ni clase de adquisición."""
    regions = x[..., 192:].reshape(*x.shape[:2], 13, 4)
    groups = [regions[:, :, :5], regions[:, :, 5:]]
    a, b = [g.mean(axis=2) for g in groups]
    halo = x[..., 178:185]
    shaft = x[..., 185:192]
    values = [a, b, a - b, halo, shaft, *[g.std(axis=2) for g in groups]]
    for v in [a, b, halo, shaft]:
        values.append(np.stack([v[..., 1] - v[..., 0], v[..., 2] - v[..., 1]], axis=2))
    obs = np.concatenate(values, axis=-1)
    return np.concatenate([obs, np.broadcast_to(obs[:, :1], obs.shape)], axis=-1)


@lru_cache(maxsize=1)
def model():
    with np.load(MODEL, allow_pickle=False) as f:
        return dict(f)


def optical_deficit(x):
    p = model()
    values = ((optics(x) - p["center"]) / p["scale"]).clip(-8, 8)
    outputs = []
    for k in range(3):
        a = values
        for i in range(4):
            a = a @ p[f"w{k}_{i}"] + p[f"b{k}_{i}"]
            if i < 3:
                a = a / (1 + np.exp(-a.clip(-30, 30)))
        outputs.append(a)
    est, log_scale = np.moveaxis(np.stack(outputs), -1, 0)
    mean = est.mean(0).clip(-0.15, 1.12)
    sd = np.sqrt(np.exp(2 * log_scale.clip(-5, 0)).mean(0) + est.var(0))
    return mean, sd.clip(0.012, 0.45)


def forward(times, target, power, law, delay):
    """Versión agregada de banco61.field, con 13 demoras y masas simétricas."""
    lag = delay[:, None] * np.linspace(0, 1, 13)
    # Aproximación a las masas del pulpejo. El lector desconoce la geometría real.
    mass = np.exp(-0.5 * ((np.arange(13) - 6) / 2.6) ** 2)
    mass /= mass.sum()

    def deficit(dt, scale):
        u = np.maximum(dt, 0) / scale
        paused = u - (u - 0.41).clip(0, 0.30)
        d = 10 ** (-(np.where(law[:, None] == 1, paused, u) ** power[:, None]))
        return (
            np.where(
                law[:, None] == 2, 0.6 * 10 ** (-u / 0.45) + 0.4 * 10 ** (-u / 1.9), d
            )
            @ mass
        )

    # Calibrar la escala de cada partícula con el tiempo de su primer cruce.
    lo, hi = np.zeros(len(target)), np.full(len(target), 60.0)
    for _ in range(32):
        mid = (hi + lo) * 0.5
        above = deficit(target[:, None] - lag, mid[:, None]) > 0.10
        hi = np.where(above, mid, hi)
        lo = np.where(above, lo, mid)
    return np.stack([deficit(t - lag, mid[:, None]) for t in times])


@lru_cache(maxsize=1)
def particles():
    """Cuadratura estratificada. Cada detención tiene un gemelo con cruce."""
    bins = np.repeat(np.arange(38), 9)
    j = np.tile(np.arange(9), 38)
    target = AXIS[bins] - 0.125
    target[bins == 0] = 0.5
    power = np.array([0.83, 1.15, 1.52, 1.87, 0.83, 1.29, 1.83, 1.0, 1.0])[j]
    law = np.array([0, 0, 0, 0, 1, 1, 1, 2, 2])[j]
    delay = np.array([0.19, 0.57, 0.24, 0.53, 0.44, 0.22, 0.62, 0.14, 0.57])[j]
    delay = np.minimum(delay, target * 0.75)
    base = forward(AXIS, target, power, law, delay)
    # La familia de banco72.fields incluye detención abrupta, suave y rebote tras T90.
    abrupt = np.maximum(0.106, base)
    limit = 0.155
    blur = 0.048
    smooth = np.where(
        base > limit + blur,
        base,
        limit + blur * np.exp(np.minimum((base - limit - blur) / blur, 0.0)),
    )
    u = np.maximum(AXIS[:, None] - target, 0.0) / 1.45
    rebound = base - 0.066 * u**2 * np.exp(2 * (1.0 - u))
    # Actividad sin cruce durante la ventana y ausencia de blanqueamiento.
    late = forward(AXIS, np.repeat([10.8, 12.9], 9), power[:18], law[:18], delay[-18:])
    none = np.zeros((38, 1))
    # Preparar 38 grupos contiguos de fechas. Después se acumula la masa censurada.
    active = np.stack([base, rebound], 2).reshape(38, -1)
    curves = np.column_stack([active, abrupt, smooth, late, none])
    w = np.where(target < 1.16, 0.03, 1.0)
    w = w / w.sum()
    prob = np.concatenate(
        [
            np.column_stack([w * 0.30, w * 0.12]).reshape(-1),
            w * 0.26,
            w * 0.14,
            np.full(late.shape[1], 0.09 / late.shape[1]),
            [0.09],
        ]
    )
    assert abs(prob.sum() - 1) < 1e-10
    assert np.array_equal(np.searchsorted(AXIS, target), bins)
    return curves.astype("f"), np.log(prob).astype("f"), active.shape[1]


def filter_batch(mean, scale, diagnostics=False):
    """Integrar una deriva de luz AR(1) por partícula. Sin remuestreo ni poda."""
    curves, prior, nactive = particles()
    n = len(mean)
    log_weights = np.broadcast_to(prior, (n, len(prior))).copy()
    offset = np.zeros_like(log_weights)
    variance = np.full((n, 1), 0.03**2, dtype="f")
    out = np.empty((n, 38, 39), dtype="f")
    if diagnostics:
        trace = np.empty((n, 38, 4), dtype="f")
    for k, curve in enumerate(curves):
        sd = scale[:, k : k + 1]
        # Deriva latente en unidades de déficit. Transición y predicción de observación.
        offset *= 0.88
        variance = 0.88**2 * variance + (0.008 + 0.24 * sd) ** 2
        noise = 0.011**2 + (1.12 * sd) ** 2
        error = mean[:, k : k + 1] - curve - offset
        total = variance + noise
        # Evidencia robusta, templada por el solapamiento de la información óptica.
        log_weights -= 1.25 * np.log1p(error * error / (4 * total))
        gain = variance / total
        offset += gain * error
        variance *= 1 - gain
        log_weights -= log_weights.max(1, keepdims=True)
        w = np.exp(log_weights)
        w /= w.sum(1, keepdims=True)
        out[:, k, :38] = w[:, :nactive].reshape(n, 38, -1).sum(2)
        out[:, k, 38] = w[:, nactive:].sum(1)
        if diagnostics:
            trace[:, k, 0] = (w * curve).sum(1)
            trace[:, k, 1] = (w * offset).sum(1)
            trace[:, k, 2] = 1 / (w**2).sum(1)
            trace[:, k, 3] = (w[:, nactive : nactive * 2]).sum(1)
    if diagnostics:
        return out, trace
    return out


def infer(x):
    """Distribución condicionada a cada prefijo de descriptores. El último bin es sin cruce."""
    x = np.asarray(x, dtype="f")
    if x.ndim != 3 or x.shape[1:] != (38, 244) or not np.isfinite(x).all():
        raise ValueError("Se esperan observaciones finitas [N,38,244]")
    out = np.empty((len(x), 38, 39), dtype="f")
    for i in range(0, len(x), 64):
        out[i : i + 64] = filter_batch(*optical_deficit(x[i : i + 64]))
    return out

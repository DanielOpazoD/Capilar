"""Continuidad del cambio de color regional a ambos lados de cada tiempo candidato."""

import numpy as np

CHANNELS = (
    "apoyo_externo",
    "avance_previo",
    "avance_posterior",
    "cambio_velocidad",
    "dispersion_posterior",
    "voto_posterior",
    "avance_central",
    "avance_periferico",
    "huella_previa",
    "huella_posterior",
    "avance_radial",
    "cambio_transversal",
)


def _fit(signal, weight, direction):
    """Pendiente por segundo sobre el mismo punto durante 1,25 s, sin rellenar huecos."""
    mass = np.zeros_like(weight)
    moment = np.zeros_like(weight)
    inertia = np.zeros_like(weight)
    sy = np.zeros_like(signal)
    sty = np.zeros_like(signal)
    for i in range(6):
        j = np.arange(38) + i * direction
        active = (j >= 0) & (j < 38)
        k = j.clip(0, 37)
        w = weight[:, k] * active[None, :, None]
        t = 0.25 * i * direction
        mass += w
        moment += w * t
        inertia += w * t * t
        wy = signal[:, k] * w
        sy += wy
        sty += wy * t
    center = moment / np.maximum(mass, 1e-9)
    spread = inertia - center * moment
    # Exigir una extensión temporal equivalente al menos a tres puntos bien apoyados.
    ok = (spread >= 0.12) & (mass >= 1.5)
    slope = (center * sy - sty) / np.maximum(spread, 1e-9)
    return np.where(ok, slope, 0.0), np.where(ok, mass / 6, 0.0)


def extract(z):
    """N × 38 × 12, retrospectivo. Cero en perfiles sin seguimiento."""
    from referencia392 import extract as external

    q = external(z).astype(float)
    n = len(q)
    if not n:
        return np.empty((0, 38, len(CHANNELS)), dtype="f")
    noise = np.asarray(z["noise"], float)
    if (noise < 0).any():
        raise ValueError("Ruido negativo")
    g, b = (np.asarray(z[k], float) for k in ("g", "b"))
    floor = np.maximum(noise[:, None, None], 0.6)
    raw = 0.74 * g + 0.26 * b
    first = np.median(raw[:, :4], axis=1, keepdims=True)
    scale = np.maximum(np.median(first, axis=2, keepdims=True), 4 * floor)
    # Primer bloque con testigo externo. Exigir apoyo antes y después.
    # Segundo bloque con diferencias espaciales que cancelan traslaciones comunes.
    base = (first - first.mean(2, keepdims=True)).clip(-scale, scale)
    centered = raw - raw.mean(2, keepdims=True)
    off = b - 1.25 * g
    radial = np.median(centered[:, :, :5], axis=2) - np.median(
        centered[:, :, 5:], axis=2
    )
    footprint = (centered * base).mean(2) / (
        (base * base).mean(2) + floor[:, :, 0] ** 2
    )
    free = np.concatenate(
        [footprint[..., None], radial[..., None] / scale, off / scale], axis=2
    )
    unit = np.ones((n, 38, 1))
    free_pre, _ = _fit(free, unit, -1)
    free_post, _ = _fit(free, unit, 1)

    signal = q[:, :, :13] * 25 / scale
    confidence = q[:, :, 13:14].clip(0, 1)
    pre, w0 = _fit(signal, confidence, -1)
    post, w1 = _fit(signal, confidence, 1)
    trust = np.minimum(w0, w1)[:, :, 0]
    before = np.median(pre, 2)
    after = np.median(post, 2)
    mad = np.median(abs(post - after[..., None]), 2)
    vote = np.mean(np.tanh(post * scale / (2 * floor)), 2)
    out = np.stack(
        (
            trust,
            before,
            after,
            after - before,
            mad,
            vote,
            np.median(post[:, :, :5], 2),
            np.median(post[:, :, 5:], 2),
            free_pre[:, :, 0],
            free_post[:, :, 0],
            free_post[:, :, 1],
            np.median(abs(free_post[:, :, 2:]), 2),
        ),
        axis=2,
    )
    out[:, :, :8] *= (trust > 0)[..., None]
    out[~np.asarray(z["valid"], bool)] = 0
    return out.clip(-3, 3).astype("f")

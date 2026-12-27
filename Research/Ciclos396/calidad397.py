"""Concordancia cromática retrospectiva en 13 regiones del pulpejo. Solo NumPy."""

import numpy as np

CHANNELS = (
    "apoyo",
    "zonas",
    "residuo",
    "dispersion",
    "transversal",
    "avance",
    "diferencial",
    "centro_borde",
)


def _smooth(x):
    before = np.concatenate((x[:, :1], x[:, :-1]), axis=1)
    after = np.concatenate((x[:, 1:], x[:, -1:]), axis=1)
    return 0.25 * (before + after) + 0.5 * x


def extract(z):
    """N × 38 × 8. Una toma cada vez, sin acceso a etiquetas ni a la meseta real."""
    valid = np.asarray(z["valid"], bool)
    if valid.ndim != 1:
        raise ValueError("Máscara inválida")
    n = len(valid)
    g, b, noise = (np.asarray(z[k], float) for k in ("g", "b", "noise"))
    if (
        g.shape != (n, 38, 13)
        or b.shape != g.shape
        or noise.shape != (n,)
        or np.any(noise < 0)
        or not all(np.isfinite(a).all() for a in (g, b, noise))
    ):
        raise ValueError("Dimensiones o datos ópticos inválidos")
    if not n:
        return np.empty((0, 38, 8), dtype="f")
    floor = np.maximum(0.6, noise[:, None, None])

    # Fijar el eje cromático por región en las primeras cuatro ventanas visibles.
    def baseline(x):
        return np.median(x[:, :4], axis=1, keepdims=True)

    g0, b0 = baseline(g), baseline(b)
    amp = np.hypot(g0, b0)
    den = np.maximum(amp, 3 * floor)
    proj = (g * g0 + b * b0) / den**2
    cross = (b * g0 - g * b0) / den**2
    along = _smooth(proj)
    across = _smooth(cross)
    chroma = 0.74 * g + 0.26 * b
    init = 0.74 * g0 + 0.26 * b0
    # El peso inicial penaliza zonas sin contraste útil y parches discrepantes.
    scale = np.maximum(np.median(init, axis=2, keepdims=True), floor)
    visibility = np.clip((init / floor - 2) / 5, 0, 1) / (
        1 + ((init - scale) / (1.5 * scale)) ** 2
    )
    local = np.median(along, axis=2, keepdims=True)
    error = along - local
    jitter = proj - along
    # Una región conserva apoyo si su evolución coincide en tiempo y dirección.
    tol = 0.08 + 1.5 * floor / den
    weight = visibility / (
        1 + (error / tol) ** 2 + (across / tol) ** 2 + (jitter / tol) ** 2
    )

    def consensus(x, w=weight):
        return (x * w).sum(2) / np.maximum(w.sum(2), 1.0e-9)

    support = weight.mean(2)
    zones = (weight > 0.4).mean(2)
    residual = consensus(along)
    scatter = np.median(abs(error), axis=2)
    transverse = np.median(abs(across), axis=2)
    # Avance en un segundo, desde la cuarta ventana hacia atrás.
    idx = np.maximum(np.arange(38) - 4, 0)
    advance = consensus(along[:, idx] - along, np.minimum(weight, weight[:, idx]))
    # Contraste diferencial entre regiones. La traslación aditiva común se cancela.
    x = init - init.mean(2, keepdims=True)
    differential = (_smooth(chroma) * x).mean(2) / (
        (x * x).mean(2) + floor[:, :, 0] ** 2
    )
    inner = np.median(along[:, :, :5], 2) - np.median(along[:, :, 5:], 2)
    out = np.stack(
        (support, zones, residual, scatter, transverse, advance, differential, inner),
        axis=2,
    )
    out[~valid] = 0.0
    return np.clip(out, -3, 3).astype("f")

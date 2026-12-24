"""Hipótesis de fin visual. Solo perfiles ópticos, sin reloj previo ni etiquetas.

La señal puede estabilizarse con una recuperación parcial. No confirma el T90.
Las constantes son hipótesis de trabajo y no umbrales psicofísicos validados.
"""

import numpy as np

GRID = 0.5 + 0.25 * np.arange(38)


def _smooth(y):
    p = np.pad(y, ((0, 0), (1, 1), (0, 0)), mode="edge")
    return (p[:, :-2] + 2 * p[:, 1:-1] + p[:, 2:]) / 4


def traces(x):
    """Devuelve curvas de evidencia y máscara de contraste inicial suficiente."""
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 3 or x.shape[1:] != (38, 124) or not np.isfinite(x).all():
        raise ValueError("Se esperan n × 38 × 124 observaciones finitas")
    if np.any(x[:, :, 31] < 0):
        raise ValueError("Ruido negativo")
    floor = np.maximum(x[:, :1, 31], 0.6)
    # Las dos estimaciones están en la misma escala logarítmica. Mantener la
    # corrección local como principal y limitar saltos al perder el testigo.
    local = x[:, :, 80:93] * 25
    external = x[:, :, 56:69] * 25
    trust = x[:, :, 69:70].clip(0, 1)
    delta = (external - local).clip(-3 * floor[..., None], 3 * floor[..., None])
    signal = _smooth(local + 0.5 * trust * delta)

    # Cada punto se normaliza con su propia palidez inicial. No se fuerza
    # retorno al origen restando el color de los últimos fotogramas.
    early = np.percentile(signal[:, :4], 75, axis=1)
    snr = early / floor
    reliable = snr >= 3
    supported = (reliable[:, :5].sum(1) >= 3) & (reliable[:, 5:].sum(1) >= 5)
    amp = np.maximum(early, 3 * floor)
    residual = signal / amp[:, None]
    inner = np.median(residual[:, :, :5], axis=2)
    outer = np.median(residual[:, :, 5:], axis=2)
    level = np.median(residual, axis=2)
    contrast = np.abs(level)
    spread = np.median(abs(residual - level[..., None]), axis=2)
    spatial = np.hypot(inner - outer, spread)
    # Derivada en un intervalo de 1 s. Incluye una alarma si el centro y
    # la periferia aún cambian en sentidos contrarios.
    i = np.arange(38)
    before = np.maximum(0, i - 2)
    after = np.minimum(37, i + 2)
    duration = GRID[after] - GRID[before]

    def speed(a):
        return (a[:, before] - a[:, after]) / duration

    rate = np.hypot(speed(level), 0.5 * speed(inner - outer))
    # El ruido puede ocultar cambios pequeños. El límite evita confundir
    # un perfil casi ilegible con una recuperación instantánea.
    noise = np.minimum(0.15, floor / np.median(amp, axis=1, keepdims=True))
    tolerance = np.hypot(0.18, 1.6 * noise)
    distance = np.sqrt(
        (contrast / tolerance) ** 2
        + (rate / np.hypot(0.20, 2 * noise)) ** 2
        + (spatial / np.hypot(0.32, 3 * noise)) ** 2
    )
    chroma = abs(x[:, :, 76])
    motion = np.maximum(0, x[:, :, 95])
    conflict = np.maximum(0, x[:, :, 70])
    quality = np.mean(((snr - 2) / 6).clip(0, 1), axis=1, keepdims=True)
    visibility = quality / (
        1 + (chroma / 0.45) ** 2 + (motion / 2) ** 2 + (conflict / 2) ** 2
    )
    return {
        "contrast": contrast,
        "rate": rate,
        "spatial": spatial,
        "distance": distance,
        "visibility": visibility,
        "supported": supported,
    }


def predict(x):
    """Primer cruce perceptual sostenido. Cero indica abstención.

    El índice de confianza describe calidad y estabilidad. No es probabilidad.
    """
    a = traces(x)
    rows = []
    for j, supported in enumerate(a["supported"]):
        d = a["distance"][j]
        v = a["visibility"][j]
        c = a["contrast"][j]
        finish = confidence = 0.0
        k = len(d) - 1
        if not supported or np.median(v[:4]) < 0.2:
            reason = "baja visibilidad inicial"
        elif np.median(c[:4]) - np.median(c[-4:]) < 0.5:
            reason = "sin descenso persistente"
        else:
            reason = "sin estabilización visible"
            # Un segundo de confirmación y veto de reaparición del contraste
            # en cualquier bloque posterior de tres ventanas consecutivas.
            rebound = np.minimum.reduce([c[:-2], c[1:-1], c[2:]]) > 0.40
            for i in range(2, len(d) - 4):
                if d[i] > 1 or np.any(rebound[i:]):
                    continue
                block = slice(i, i + 5)
                if (d[block] <= 1.10).sum() < 4 or (v[block] >= 0.20).sum() < 4:
                    continue
                if v[i] < 0.20:
                    continue
                k = i
                finish = GRID[k]
                if d[k - 1] > 1:
                    finish -= 0.25 * (1 - d[k]) / (d[k - 1] - d[k])
                confidence = np.median(v[block]) / (1 + np.std(d[block]))
                reason = "fin visual experimental"
                break
        row = {
            s: float(a[s][j, k]) for s in ("contrast", "rate", "spatial", "visibility")
        }
        row.update(time=float(finish), confidence=float(confidence), reason=reason)
        rows.append(row)
    return rows

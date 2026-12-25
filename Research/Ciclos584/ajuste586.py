"""Estimación paramétrica de T90 con tres observaciones y dos fuentes auxiliares.

La rejilla comienza en la retirada anotada. Se admite confirmación hasta el
segundo 10 solo para tiempos de cruce que pertenecen a los primeros 8 s.
Las precisiones de ajuste y los márgenes son diagnósticos, sin calibración clínica.
"""

import numpy as np

_TIME = np.arange(101) * 0.1
_LOG = np.log(np.maximum(_TIME, 1e-8))


def _profile(y, noise):
    """Ajuste por canal con amplitud libre y el cero fijado por la calibración.

    Cada fila corresponde a una sola fuente de una sola toma. El parámetro
    temporal fecha directamente el 90 % sin tener que muestrear el cruce.
    """
    n = len(y)
    scale = np.maximum(0.006, np.max(y[:, :4], axis=1))
    z = y / scale[:, None]
    log_d = np.full(n, np.log(4.5))
    log_p = np.full(n, np.log(1.2))
    for iteration in range(9):
        l = _LOG - log_d[:, None]
        p = np.exp(log_p[:, None])
        h = np.log(10) * np.exp(l * p)
        h[:, 0] = 0
        f = np.exp(-h)
        dd = f * h * p
        dp = -l * dd
        # Perfilamos la amplitud en cada paso y proyectamos las derivadas
        # en la dirección ortogonal a esa variable.
        ff = np.sum(f * f, 1)
        a = np.sum(f * z, 1) / ff
        error = z - a[:, None] * f
        dd -= f * (np.sum(f * dd, 1) / ff)[:, None]
        dp -= f * (np.sum(f * dp, 1) / ff)[:, None]
        m = np.sum(dd * dd, 1) + 1e-6
        o = np.sum(dp * dp, 1) + 1e-6
        h12 = np.sum(dd * dp, 1)
        determinant = m * o - h12 * h12
        if iteration < 8:
            g = np.sum(dd * error, 1)
            b = np.sum(dp * error, 1)
            factor = 1 / (determinant * np.maximum(a, 0.08))
            log_d = np.clip(
                log_d + np.clip((o * g - h12 * b) * factor, -0.61, 0.61),
                np.log(0.35),
                np.log(16.0),
            )
            log_p = np.clip(
                log_p + np.clip((m * b - h12 * g) * factor, -0.52, 0.52),
                np.log(0.42),
                np.log(2.8),
            )
    amp = a * scale
    den = np.maximum(0.003, amp)
    d = np.exp(log_d)
    residual = error * (scale / den)[:, None]
    rms = np.sqrt(np.mean(residual**2, 1))
    # Influencia temporal por muestra, agrupada en bloques de medio segundo.
    influence = (
        d[:, None] * (dd * o[:, None] - dp * h12[:, None]) / determinant[:, None]
    )
    blocks = (residual * influence)[:, 1:].reshape(n, 20, 5).sum(2)
    robust = np.sqrt(np.sum(blocks**2, 1) + (influence[:, 0] * residual[:, 0]) ** 2)
    iid = d * np.sqrt(o / determinant) * np.maximum(rms, noise / den)
    sigma = np.maximum(iid, robust)
    # Evidencia contra una curva detenida justo al umbral. La cola no se
    # reescala para calcular el basal. Se descuentan oscilaciones por bloques.
    tail = y[:, -15:] / den[:, None]
    level = tail.mean(1)
    late_error = residual[:, -15:].reshape(n, 3, 5).mean(2)
    variability = np.sqrt((late_error**2).mean(1))
    se = np.maximum.reduce(
        [np.full(n, 0.002), noise / den / np.sqrt(15), variability / np.sqrt(3)]
    )
    margin = (0.1 - level) / se
    return d, np.exp(log_p), amp, rms, sigma, margin, level


def _cross(y):
    """Comparador directo con confirmación sostenida y sin extrapolación."""
    # Media de siete muestras, sin usar ceros fuera de la grabación.
    sums = np.cumsum(np.pad(y, ((0, 0), (1, 0))), 1)
    avg = (sums[:, 7:] - sums[:, :-7]) / 7
    last = np.max(np.where(avg > 0.1, np.arange(avg.shape[1]), -1), 1)
    j = last.clip(0, avg.shape[1] - 2)
    low = avg[np.arange(len(j)), j]
    high = avg[np.arange(len(j)), j + 1]
    offset = np.clip((low - 0.1) / np.maximum(1.0e-8, low - high), 0, 1)
    return np.where(
        (last >= 0) & (last < avg.shape[1] - 1), (0.1 * (last + 3 + offset)), np.nan
    )


def _block(x):
    valid = (
        np.isfinite(x).all((1, 2))
        & (x[:, :, 9:] > 0).all((1, 2))
        & (x[:, :, 9:] <= 1).all((1, 2))
        & (x[:, :, 6:9] >= 0).all((1, 2))
    )
    # Los huecos siempre invalidan la observación completa, sin imputación.
    safe = np.where(valid[:, None, None], x, 0.0)
    n = len(safe)
    y = safe[:, :, :3].transpose(0, 2, 1).reshape(-1, 101)
    noise = safe[:, :, 6:9].max(1).reshape(-1)
    d, p, amplitude, rms, uncertainty, evidence, level = [
        v.reshape(n, 3) for v in _profile(y, noise)
    ]
    den = np.maximum(0.003, amplitude)
    snr = amplitude / np.maximum(0.00005, noise.reshape(n, 3))
    witnesses = safe[:, :, 3:6]
    drift = np.abs(witnesses[:, 1:].reshape(n, 20, 5, 3).mean(2)).max(1) / den
    # Evitar que la imagen pasiva monopolice la estimación cuando es más nítida.
    precision = 1 / np.maximum(0.025, uncertainty)
    precision = np.minimum(
        precision, np.maximum(precision.mean(1, keepdims=True), 0.01) * 1.4
    )
    weights = precision * np.array([0.5, 1.0, 1.0])
    weights /= weights.sum(1, keepdims=True)
    t = np.sum(weights * d, 1)
    fraction = (y.reshape(n, 3, 101) / den[:, :, None] * weights[:, :, None]).sum(1)
    crossing = _cross(fraction)
    disagreement = np.ptp(d, axis=1)
    # No dar por independientes los errores de fuentes que comparten la cámara.
    sigma = np.sqrt(
        (weights * (d - t[:, None]) ** 2).sum(1) + (weights * uncertainty).sum(1) ** 2
    )
    margin = evidence.min(1)
    witness = drift.max(1)
    min_snr = snr.min(1)
    ratio = amplitude.min(1) / den.max(1)
    quality = safe[:, :, 9:].mean(1).min(1)
    # La rama de desarrollo encontró sombras de doble iluminación con tiempos
    # concordantes pero amplitudes distintas. Requiere calibración entre fuentes.
    # Una modulación idéntica de los tres canales sigue siendo indistinguible.
    ok = (
        valid
        & (quality >= 0.65)
        & (min_snr >= 8)
        & (amplitude.min(1) > 0.007)
        & (ratio > 0.90)
        & (witness < 0.14)
    )
    ok &= (
        (rms.max(1) < 0.12)
        & (p.min(1) > 0.48)
        & (p.max(1) < 2.6)
        & (disagreement < 0.55)
    )
    ok &= (margin > 2.4) & (sigma < 0.26) & (t + 1.5 * sigma < 8) & (t > 0.5)
    ok &= abs(crossing - t) < 0.50
    result = {
        "t": t,
        "sigma": sigma,
        "margin": margin,
        "disagreement": disagreement,
        "amp0": amplitude[:, 0],
        "amp1": amplitude[:, 1],
        "amp2": amplitude[:, 2],
        "margin0": evidence[:, 0],
        "margin1": evidence[:, 1],
        "margin2": evidence[:, 2],
        "t0": d[:, 0],
        "t1": d[:, 1],
        "t2": d[:, 2],
        "crossing": crossing,
        "tail": level.max(1),
        "min_snr": min_snr,
        "witness": witness,
        "ratio": ratio,
        "rms": rms.max(1),
        "quality": quality,
        "shape": (p * weights).sum(1),
    }
    return {**{k: np.where(valid, v, np.nan) for k, v in result.items()}, "ok": ok}


def fit(x):
    """Devuelve vectores de longitud N, siempre un resultado por toma.

    x[N,101,12] contiene déficit RGB, A y B, sus tres testigos en unidades
    logarítmicas, tres desviaciones de ruido en reposo y tres calidades [0,1].
    La rejilla fija es de 10 Hz. t puede superar 8, solo ok permite una cifra.
    """
    x = np.asarray(x)
    if x.ndim != 3 or x.shape[1:] != (101, 12):
        raise ValueError("Se requieren 101 instantes y 12 canales")
    if not len(x):
        return {k: v[:0] for k, v in _block(np.zeros((1, 101, 12))).items()}
    pieces = [_block(x[i : i + 256].astype(float)) for i in range(0, len(x), 256)]
    return {k: np.concatenate([piece[k] for piece in pieces]) for k in pieces[0]}

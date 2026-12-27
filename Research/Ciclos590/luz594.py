"""594C. Sensibilidad a referencias de iluminación con LED continuo ya encendido."""

import numpy as np
from ajuste586 import _profile


def stationary(z, pos, ratio):
    # El cociente se obtuvo antes de comprimir. Describe una sensibilidad
    # relativa en verde, no equivale a irradiancia en el momento del T90.
    ratio = np.asarray(ratio, float)
    if (
        ratio.shape != (21,)
        or not np.isfinite(ratio).all()
        or not np.isfinite(z).all()
        or not np.isfinite(pos).all()
        or np.any((ratio <= 0) | (ratio >= 1))
        or np.median(ratio) > 0.85
        or np.max(np.linalg.norm(pos - pos[:20].mean(0), axis=1)) > 0.05
    ):
        return None
    # Dos hipótesis extremas de cambio común. (1) Afecta a toda la iluminación.
    # (2) Solo al ambiente, con el LED fijo. Mediana de ocho testigos.
    y = z[:, :, 2] - np.median(z[:14, :, 2], axis=0)
    a = np.expm1(y / 22)
    estimates = []
    for gain in (np.ones(21), ratio):
        light = np.median(a[:, 13:] / gain[13:], axis=1)
        baseline = 1 + light[:, None] * gain[:13]
        if np.min(baseline) <= 0:
            return None
        diff = y[:, :13] / 22 - np.log(baseline)
        estimates.append(np.median(diff, axis=1))
    signal = np.stack(estimates)
    noise = signal[:, 14:20].std(1)
    d, _, amp, _, s, m, l = _profile(signal[:, 20:], noise)
    if np.min(amp) < 0.009 or np.max(s) > 0.28 or np.min(m) < 1.2 or np.max(l) >= 0.10:
        return None
    return d


def led(c, check):
    # Admisión secundaria solo con fuente calibrada y corroboración de ambos relojes.
    if check is None or not c["good"] or c["score"] <= 0.85:
        return np.nan
    if np.max(np.abs(check - c["time"])) >= 0.25 or np.ptp(check) > 0.12:
        return np.nan
    return float(c["time"])

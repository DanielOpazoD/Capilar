"""Control de iluminación común en señales fijas, sin alterar el conjunto de vídeos."""

import numpy as np


def illumination(x):
    a = x.copy()
    # Congelar a 0,57 s y producir un cambio de ganancia común, sin recuperación diferencial.
    n = a.shape[1]
    a[:, :, :132] = a[:, 10:11, :132]
    gain = np.linspace(0.82, 1.04, n, dtype="f")[None, :, None]
    a[:, :, :99] = (a[:, :, :99] * gain).clip(0, 255)
    a[:, :, 99:132] *= a[:, :, :99].reshape(len(a), n, 33, 3).max(-1) < 250
    a[:, :, 137:140] = a[:, :, :75].reshape(len(a), n, 25, 3).mean(2)
    return a


def drift(x):
    # Gradiente de brillo local en el pulpejo. La falange no cambia.
    a = x.copy()
    t = a[:, :, 140:141]
    gain = 1 + 0.10 * np.exp(-1.45 * np.maximum(t - 0.55, 0))
    a[:, :, :75] = (a[:, :, :75] * gain).clip(0, 255)
    y = a[:, :, :75].reshape(len(a), len(t[0]), 25, 3)
    a[:, :, 99:124] *= y.max(-1) < 250
    a[:, :, 137:140] = y.mean(2)
    a[:, :, 145] *= (y[:, :, :, :2].max(-1) < 250).mean(2)
    return a

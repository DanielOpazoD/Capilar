"""Origen de tiempo, visibilidad y coordenadas retrospectivas a partir del vídeo, sin etiquetas."""

import numpy as np


def clock(n, fps):
    return np.rint(np.arange(n) * float(fps) / 4) / float(fps)


def onset(q, z, t):
    # Primera transición con contacto previo y salida persistente. Fijarla al confirmarla.
    f = np.median(q[:, :, 0], 0)
    v = np.median(z[:, :, :, 2], axis=(0, 2))
    for j in range(2, len(t) - 3):
        if f[j - 1] > 0 or f[j] < 0 or f[j + 1] < 0 or f[j + 2] < 0:
            continue
        if min(v[max(0, j - 6) : j]) > 0.55 or max(v[j : j + 4]) < 0.55:
            continue
        a = slice(j - 2, j + 3)
        times = t[a] - f[a]
        valid = np.abs(f[a]) < 0.75
        if valid.any():
            start = np.median(times[valid])
        else:
            start = (t[j] + t[j - 1]) * 0.5
        return float(np.clip(start, t[j - 2], t[j + 1])), j + 3
    return None, None


def retrospective(q, z, t):
    start, k = onset(q, z, t)
    points = z.mean(0).copy()
    if start is None:
        points[:, :, 2] = 0
        return None, None, points
    # El primer tramo se asigna al identificar el blanco. Se devuelve solo para visualización.
    # No aporta muestras futuras a la decisión y no se mide el color debajo del operador.
    ref = np.median(z[:, k - 1 : k + 1, :, 5:7], axis=(0, 1))
    prior = t < start - 1.65
    points[prior, :, :2] = ref
    points[prior, :, 3:5] = 0
    points[~prior & (t < start), :, 2] = 0
    return start, k, points

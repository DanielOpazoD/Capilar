"""Seis vistas del contacto y tres planos de cambio, sin reloj absoluto ni etiquetas."""

import cv2 as cv
import numpy as np
from sensor534 import release

TIMES = (-0.17, 0.033, 0.1, 0.20, 0.34, 0.60)


def trajectory(f, t):
    n = np.searchsorted(t, 2.12)
    i, q, _ = release(f[:n], t[:n])
    indices = [int(np.argmin(abs(t - t[i] - d))) for d in TIMES]
    planes = np.stack(
        [cv.resize(f[k, :108], (36, 36), interpolation=cv.INTER_AREA) for k in indices]
    )
    diffs = (
        np.abs(np.diff(planes[[0, 2, 4, 5]].astype("f"), axis=0))
        .mean(3)
        .astype("uint8")
    )
    return (
        np.concatenate((planes.transpose(0, 3, 1, 2).reshape(18, 36, 36), diffs)),
        i,
        indices[-1],
        q,
    )

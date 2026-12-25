"""El área cambia de color. ¿Cambia también la distribución de ese cambio en el pulpejo?"""

import numpy as np


def geometry(x, d, shape):
    a = np.nan_to_num(x.astype(float), posinf=0, neginf=0)
    n, k = a.shape[:2]
    u = np.arange(k)[None, :] * 0.1
    saved = np.maximum(0.25, d[:, None])
    f = 10 ** (-((u / saved) ** shape[:, None]))
    chroma = a[:, :, 26]
    g = a[:, :, 29:31]
    phase = f * (1 - f)
    # Restar el gradiente constante y el que cambia en proporción a la amplitud global.
    # Comparar recuperación espacial transitoria frente a un cambio rígido. No usar el promedio
    # del error para esconder un desajuste en el breve tramo inicial.
    design = np.stack([np.ones_like(f), chroma, phase], 2)
    trans = design.transpose(0, 2, 1)
    normal = trans @ design + np.eye(3) * 1.0e-8
    coeff = np.linalg.solve(normal, trans @ g)
    pred = design @ coeff
    resid = g - pred
    signal = np.linalg.norm(coeff[:, 2], axis=1)
    energy = (resid**2).sum((1, 2))
    jitter = (np.diff(resid, axis=1) ** 2).sum((1, 2)) * 0.5
    scale = np.sqrt(energy / (2 * k))
    significance = signal / np.sqrt(
        (np.linalg.inv(normal)[:, 2, 2]) * (scale**2 + 0.000001)
    )
    smoothed = resid[:, 1:].reshape(n, -1, 5, 2).mean(2)
    low = (smoothed**2).sum((1, 2)) * 5
    wander = np.sqrt(low / np.maximum(1.0e-8, energy))
    roughness = np.sqrt(jitter / np.maximum(1.0e-8, energy))
    # Repetir el cálculo con dos subconjuntos intercalados,
    # usando las mismas referencias y ocultando bloques alternos de 0,5 s.
    mask = (np.arange(k) // 5) % 2

    def half(j):
        part = design[:, mask == j]
        tt = part.transpose(0, 2, 1)
        return np.linalg.solve(tt @ part + np.eye(3) * 1.0e-8, tt @ g[:, mask == j])[
            :, 2
        ]

    stability = np.linalg.norm(half(1) - half(0), axis=1) / np.maximum(0.015, signal)
    return {
        "significance": significance,
        "wander": wander,
        "rough": roughness,
        "stability": stability,
    }

"""Proyección local en RGB lineal logarítmico, con interpolación del borde."""

import numpy as np
from atlas181 import GRID, M

XY = M.T @ GRID
A = np.column_stack([np.ones(13), XY])
ACHROMATIC = np.ones(3) / np.sqrt(3)


def flatten(x):
    """Ajustar cada ventana independientemente con ocho zonas periféricas."""
    p = x[:, :, 14:66].reshape(len(x), 38, 13, 4).astype(float)
    out = p[:, :, 5:, :3]
    quality = p[:, :, 5:, 3].clip(0, 1)
    weight = 0.05 + quality
    for _ in range(3):
        d = A[5:].T * weight[..., None, :]
        coef = np.linalg.solve(d @ A[5:], d @ out)
        delta = np.linalg.norm(out - A[5:] @ coef, axis=-1)
        weight = (0.05 + quality) / np.hypot(1, delta / 0.12)
    return p[:, :, :5, :3] - A[:5] @ coef, coef


def signature(x):
    if x.ndim != 3 or x.shape[1:] != (38, 92) or not np.isfinite(x).all():
        raise ValueError("Perfil inválido")
    color, plane = flatten(x)
    # El primer color ya puede haber recuperado una fracción del contraste.
    early = color[:, :3].mean(1)
    early -= early.mean(-1, keepdims=True)
    # Proyección perpendicular al cambio observado en el borde y al gris.
    u = plane[:, -6:, 0].mean(1) - plane[:, :5, 0].mean(1)
    w = np.cross(ACHROMATIC, u)
    w /= np.linalg.norm(w, axis=-1, keepdims=True).clip(0.001)
    signal = (early * w[:, None]).sum(-1)
    norm = np.linalg.norm(early, axis=(1, 2)).clip(0.001)
    visible = np.linalg.norm(signal, axis=1) / norm
    curve = (color * early[:, None]).sum((2, 3)) / norm[:, None] ** 2
    rg = color[..., 1] - color[..., 0]
    gain = rg[:, :3].mean(1) - rg[:, -6:].mean(1)
    return {
        "strength": norm / np.sqrt(5),
        "visible": visible,
        "count": (gain > 0.04).sum(1),
        "fall": np.median(gain, axis=1),
        "tail": np.median(curve[:, -6:], axis=1),
        "noise": np.median(np.abs(np.diff(curve, axis=1)), axis=1),
    }

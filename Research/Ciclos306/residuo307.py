"""Deslizamiento residual dentro de la retícula ya seguida, en unidades del radio de muestreo."""

from functools import lru_cache

import numpy as np


@lru_cache(None)
def basis():
    from atlas80 import GRID
    from atlas181 import ZONE, M

    delta = GRID[:, None] - GRID[None]
    d2 = (delta**2).sum(2)
    w = np.exp(-d2 / 0.24)
    w /= w.sum(1, keepdims=True)
    # Derivada de la interpolación local normalizada respecto de cada coordenada.
    g = (
        -2
        / 0.24
        * w[:, :, None]
        * (delta - (w[:, :, None] * delta).sum(1, keepdims=True))
    )
    return w, g[:, :, 0].copy(), g[:, :, 1].copy(), M, ZONE


def adjust(raw, x):
    w, gx, gy, m, _zone = basis()
    u = raw[:, :, :127, :3].astype("f") / 255
    lin = np.where(u < 0.04045, u / 12.92, ((u + 0.055) / 1.055) ** 2.4)
    rgb = 4 * np.log(0.012 + lin)
    # Rojo y azul para la textura. No se ajusta el registro contra la curva verde.
    texture = 0.5 * (rgb[..., 0] + rgb[..., 2])
    high = texture - texture @ w.T
    ref = high[:, 0]
    a = ref @ gx.T
    b = ref @ gy.T
    change = high[:, 1:] - ref[:, None]
    q = 0.1 + raw[:, 1:, :127, 3].astype("f").clip(0, 1)
    q = q / np.hypot(1, change / 0.12)

    def pool(signal):
        return (q * signal[:, None]) @ m

    xx = pool(a * a) + 0.003
    yy = pool(b * b) + 0.003
    xy = pool(a * b)
    tx = ((q * change) * a[:, None]) @ m
    ty = ((q * change) * b[:, None]) @ m
    det = xx * yy - xy**2
    dx = (yy * tx - xy * ty) / det
    dy = (xx * ty - xy * tx) / det
    norm = np.hypot(dx, dy)
    k = np.maximum(norm / 0.18, 1.0)
    dx, dy = dx / k, dy / k
    pose = np.stack([dx, dy], axis=3)
    consensus = np.median(pose, axis=2, keepdims=True)
    # Solo se corrige el gradiente basal del tejido, no el de la respuesta de color.
    baseline = rgb[:, 0]
    slope_x = (m.T @ gx @ baseline)[:, None]
    slope_y = (m.T @ gy @ baseline)[:, None]
    shift = slope_x * dx[:, :, :, None] + slope_y * dy[:, :, :, None]
    out = x.astype("f", copy=True)
    out[:, :, 14:66].reshape(len(x), 38, 13, 4)[..., :3] -= shift
    dispersion = np.linalg.norm(pose - consensus, axis=3)
    stats = {
        "slip": np.median(np.linalg.norm(consensus, axis=3), axis=(1, 2)),
        "shear": np.median(dispersion, axis=(1, 2)),
        "jitter": np.mean(abs(np.diff(pose, axis=1)), axis=(1, 2, 3)),
        "correction": np.mean(abs(shift), axis=(1, 2, 3)),
        "clipping": (norm > 0.18).mean(axis=(1, 2)),
        "texture": np.mean(abs(ref), axis=1),
    }
    return out, stats, pose

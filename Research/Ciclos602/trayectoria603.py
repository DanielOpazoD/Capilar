"""Modelo retrospectivo del color de las 13 zonas. Entrada de dos segundos de reposo y diez tras la retirada."""

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from observacion576 import PLANE, C

from extraer602 import paths

STEPS = 21
WIDTH = 32
# Modos espaciales del residuo con amplitud y pendiente separadas.
Q = np.column_stack(
    [np.ones(13), C, np.sum(C * C, 1), C[:, 0] * C[:, 1], C[:, 0] ** 2 - C[:, 1] ** 2]
)
B = np.linalg.qr(Q)[0]


def trace(z):
    v = np.asarray(z, float)
    if not np.isfinite(v).all():
        return np.zeros((STEPS, WIDTH), "f")
    v = v - np.median(v[:20], 0)
    # Extremos de intervalos de medio segundo. Conservar la primera muestra.
    w = np.concatenate((v[20:21], v[21:].reshape(20, 5, 21, 3).mean(1)))
    center = w[:, :13]
    ring = w[:, 13:]
    ref = ring.mean(1)
    alt = np.median(ring, 1)
    # Anillo robusto. La pendiente espacial la estiman los ocho testigos.
    a = center - np.einsum("ij,tjk->tik", PLANE, ring) + (ref - alt)[:, None, :]
    mean = a.mean(1)
    # Cada zona puede tener amplitud y un pequeño desfase específico. Bajo
    # este supuesto, su déficit es una combinación de d y d·(1-d).
    # Un aporte de otra fuente rompe la continuidad de esa relación.
    init = 0.8 * mean[0] + 0.2 * mean[1]
    factor = max(0.16, np.linalg.norm(init))
    axis = init / factor
    d = mean @ axis / factor
    x = np.c_[d, d * (1 - d.clip(-0.2, 1.2))]
    basis = np.linalg.solve(x.T @ x + np.diag([0.0002, 0.006]), x.T)
    projection = a.reshape(21, -1)
    residual = (projection - x @ (basis @ projection)).reshape(a.shape)
    along = residual @ axis
    modes = along @ B
    direction = mean - d[:, None] * init
    transversal = residual - along[..., None] * axis
    # Prueba colorimétrica independiente de la distribución espacial:
    # aprender la relación entre canales durante la fase de mayor contraste.
    lum = mean[:, 0]
    weights = (abs(lum) / max(0.12, abs(lum[0]))).clip(0, 1) ** 3
    coeff = ((lum * weights) @ mean[:, 1:]) / (weights @ lum**2 + 0.0001)
    off = mean[:, 1:] - lum[:, None] * coeff
    slope = np.diff(off, axis=0, prepend=off[:1])

    def rms(t):
        return np.sqrt(np.mean(t * t, axis=1))

    hi = along - modes @ B.T
    residual_color = residual.mean(1)
    # Las primeras 11 componentes representan el movimiento de la huella.
    out = np.column_stack(
        (
            d,
            modes,
            rms(hi),
            rms(along),
            rms(transversal).mean(1),
            rms(transversal - transversal.mean(1, keepdims=True)).mean(1),
            direction,
            residual_color,
            off,
            slope,
            ref - alt,
            alt,
            np.std(ring, axis=1),
            mean[:, 0],
            np.std(a[:, :, 0], 1),
        )
    )
    assert out.shape == (STEPS, WIDTH)
    return np.arcsinh(out * 20).clip(-7, 7).astype("f")


def save(path):
    with np.load(path) as f:
        a = np.stack([trace(z) for z in f["z"]])
    np.save(path.with_name("curve" + path.stem[3:] + ".npy"), a)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        with ProcessPoolExecutor(6) as pool:
            print(name, len(list(pool.map(save, paths(name)))), flush=True)

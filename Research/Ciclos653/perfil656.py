"""Contraste del contorno del tejido y cambios de dirección a distintas escalas."""

import numpy as np
from dominio596 import XY

import fisica655

X, Y = XY.T
CORE = (np.arange(21) < 13).astype(float)
# Proyección con respuesta unitaria al parche y nula a un fondo suave.
BASIS = np.stack([CORE, np.ones(21), X, Y, X * X, X * Y, Y * Y], axis=1)
WEIGHTS = np.stack([np.linalg.pinv(BASIS[:, :k])[0] for k in (4, 7)])
EXTRA = (
    "late",
    "curl",
    "pre",
    "orth",
    "orthNoise",
    "turn",
    "bend",
    "norm",
    "resid",
    "lateral",
    "mix",
    "hinge",
    "swing",
    "bendNoise",
    "hingeNoise",
    "tilt",
    "axis",
    "resid8",
)
FIELDS = fisica655.FIELDS + tuple(
    f"{mode}_{k}" for mode in ("linear", "quad") for k in EXTRA
)


def norm(a):
    return np.sqrt(np.sum(a * a, axis=-1))


def projection(curve):
    pre = curve[:, :20]
    y = curve[:, 20:] - pre.mean(1, keepdims=True)
    noise = np.sqrt(pre.var(1).sum(-1)) + 0.003
    # Ajuste en los primeros instantes y corrección de la dirección a baja frecuencia.
    a = y[:, :4].mean(1, keepdims=True)
    strength = norm(a[:, 0])
    proj = lambda p, q: (p * q).sum(-1) / (np.square(q).sum(-1) + 1e-5)
    u = proj(y, a)
    first = u.copy()
    first[:, 38:] = 0
    b = (y * first[:, :, None]).sum(1, keepdims=True) / (
        np.square(first).sum(1)[:, None, None] + 0.01
    )
    rel = proj(y, b)
    orth = y - b * rel[:, :, None]
    curl = orth[:, 84:].mean(1)
    turn = orth[:, 48:65].mean(1)
    # Regresión de la componente perpendicular contra tres posibles compensaciones
    # progresivas del déficit, con tiempos de inicio estimados en la propia toma.
    hinge = np.maximum(np.array([0.12, 0.17, 0.24])[None, :, None] - rel[:, None, :], 0)
    hinge /= np.sqrt(np.square(hinge).sum(-1, keepdims=True) + 0.01)
    pressure = norm(hinge @ orth).max(1)
    diff = orth[:, 5:] - orth[:, :-5]
    rms = np.sqrt(np.square(diff).mean((1, 2))) + 0.002
    v = norm(curl)
    return np.column_stack(
        (
            norm(y[:, 84:].mean(1)),
            v,
            noise,
            v / noise,
            v / rms,
            norm(turn),
            norm(curl - turn),
            strength,
            rel[:, 84:].mean(1),
            norm(orth[:, 20:].mean(1)),
            norm(b[:, 0] - a[:, 0]),
            pressure,
            norm(diff).max(1),
            norm(curl - turn) / rms,
            pressure / rms,
            pressure / noise,
            rel[:, 45:55].mean(1),
            rel[:, 76:85].mean(1),
        )
    )


def profile(z):
    z = np.asarray(z)
    if z.ndim != 4 or z.shape[1:] != (121, 21, 3):
        raise ValueError("Dimensiones del contraste espacial")
    ok = np.isfinite(z).all((1, 2, 3))
    dual = WEIGHTS @ np.where(ok[:, None, None, None], z, 0.0)
    vals = np.column_stack([projection(dual[:, :, j]) for j in (0, 1)])
    return np.where(ok[:, None], vals, 0.0)


def extract(z, q, pos):
    return np.column_stack((fisica655.extract(z, q, pos), profile(z)))


def save(bank):
    from banco653 import WORK, blocks

    result = np.vstack([profile(z) for z, _, _ in blocks(bank)])
    file = WORK / f"{bank}_perfil.npy"
    tmp = file.with_suffix(".tmp.npy")
    np.save(tmp, result)
    tmp.replace(file)
    print(bank, len(result), flush=True)


if __name__ == "__main__":
    import sys
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(4) as workers:
        list(workers.map(save, sys.argv[1:]))

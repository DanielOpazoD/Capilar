"""Campo local de contaminación óptica. No requiere etiquetas ni otros videos."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

WEIGHTS = Path(__file__).with_name("Pesos399.json")
# Centros del atlas80. El centro y los dos anillos tienen 1, 4 y 8 anclas.
_ANGLE = np.arange(8) * np.pi / 4
_RING = np.column_stack((np.cos(_ANGLE), np.sin(_ANGLE)))
XY = np.vstack([np.zeros((1, 2)), 0.78 * _RING[::2], 1.49 * _RING])
_RADIUS = np.linalg.norm(XY, axis=1)
_LOCAL = np.exp(-np.sum((XY[None, :, :] - XY[:, None, :]) ** 2, axis=2) / 0.9)
_LOCAL /= _LOCAL.sum(1, keepdims=True)
_GRAD = XY / (XY**2).sum(0)
_CORONA = np.eye(3)[np.r_[0, np.ones(4, int), np.full(8, 2, int)]]


@lru_cache(maxsize=1)
def parameters():
    return np.asarray(json.loads(WEIGHTS.read_text())["coefficients"], float)


def fields(z):
    valid = np.asarray(z["valid"], bool)
    if valid.ndim != 1:
        raise ValueError("Máscara de seguimiento inválida")
    n = len(valid)

    def arr(k, d):
        a = np.asarray(z[k], float)
        if a.shape != (n, 38, d) or not np.isfinite(a).all():
            raise ValueError(f"Perfil inválido en {k}")
        return a

    g, b = arr("g", 13), arr("b", 13)
    x, r = arr("x", 33), arr("ref", 15)
    q = arr("confidence", 4)
    signal = 0.74 * g + 0.26 * b
    # El término azul residual se anula en el eje cromático nominal de recuperación.
    off = (b - 1.25 * g).clip(-12, 12)
    field = off @ _LOCAL.T
    texture = field - field[:, :3].mean(1, keepdims=True)
    tilt = texture @ _GRAD
    # Indicadores de proximidad al movimiento, no deformación métrica 3D.
    support = x[:, :, [8, 17, 26]].clip(0, 1) @ _CORONA.T
    speed = x[:, :, 30:31].clip(0, 5)
    delta = field - field[:, np.maximum(0, np.arange(38) - 1)]
    instability = speed * (1 - support) + np.abs(delta) / 3
    aux = np.concatenate(
        [tilt / 5, np.median(instability, axis=2, keepdims=True)], axis=2
    )
    # El rojo observado en tres coronas retiene variaciones locales de sombreado.
    shade = x[:, :, [0, 9, 18]].clip(-16, 16) @ _CORONA.T
    ext = r[:, :, :3]
    shaft = r[:, :, 3:6]
    reliability = (q[:, :, :1] / (1 + (q[:, :, 1:2] / 3) ** 2)).clip(0, 1)
    chroma = ext[:, :, 1:] - ext[:, :, :1]
    witness = np.concatenate((ext, shaft, reliability * chroma), axis=2)
    local = np.stack(
        (
            shade,
            shade * (1 - support),
            field,
            texture,
            delta,
            field * speed / (1 + speed),
            field * (1 - support),
        ),
        axis=3,
    )
    design = np.concatenate(
        (np.broadcast_to(witness[:, :, None, :], (*signal.shape, 8)), local), axis=3
    )
    return signal, design, aux


def extract(z):
    """Devuelve (N,38,16), núcleos corregidos y tres indicadores de deformación aparente."""
    signal, design, aux = fields(z)
    correction = np.einsum("ntij,ij->nti", design, parameters()).clip(-6, 6)
    result = np.concatenate(((signal - correction) / 25, aux), axis=2)
    result[~np.asarray(z["valid"], bool)] = 0
    return result.clip(-3, 4).astype(np.float32)

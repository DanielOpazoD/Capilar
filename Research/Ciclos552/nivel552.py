"""Cambios cromáticos regionales. No usa el extremo de la película para fijar la escala."""

from functools import lru_cache

import numpy as np
from canales547 import quality
from contacto546 import estimate
from portar550 import portable

from campos552 import SAMPLES

T = SAMPLES / 30
N = len(T)
IX = np.r_[SAMPLES[:28] - 7, np.arange(66, 105)]
POSITION = np.arange(13)
BIN = np.minimum(2, POSITION // 4)
CELL = (BIN[:, None] * 3 + BIN).ravel()
# 9 sectores. Un punto se agrega exactamente una vez.
K = np.eye(9, dtype="f")[CELL].T
K /= K.sum(1, keepdims=True)
F = 9 * 9 + 12
load = lru_cache(None)(portable)


def fixed(x, raw, desc):
    return estimate(load(), x, raw, desc)


def observations(x, raw, anchor):
    # Mismas coordenadas materiales y pesos en toda la toma. BGR y falange en logaritmos.
    c = raw[:, IX, :, :3]
    shaft = x[:, IX, 75:99].reshape(*c.shape[:2], 8, 3)

    def remove(a):
        log = np.log(a.clip(8))
        q = quality(a)
        return log - log[:, 2:4].mean(1, keepdims=True), np.minimum(
            q, q[:, 2:4].min(1, keepdims=True)
        )

    d, q = remove(c)
    a, r = remove(shaft)
    support = r.sum(2, keepdims=True)
    drift = (a * r).sum(2, keepdims=True) / support.clip(0.01)
    q *= np.minimum(support / 3, 1)
    w = np.broadcast_to(anchor[:, None, :, 2:], q.shape[:-1] + (1,))
    pigment = 22 * (d - drift)
    # Soporte cromático compartido para evitar que el rojo recortado parezca un final.
    mass = q.min(-1, keepdims=True) * w
    avg = K @ np.concatenate(
        [
            mass * pigment,
            mass,
            w * np.minimum(q[:, :, :, :1], q[:, :, :, 1:2]),
            w * anchor[:, None, :, :2],
            w,
        ],
        -1,
    )
    color = avg[:, :, :, :3] / avg[:, :, :, 3:4].clip(0.06)
    delta = (color[:, :, :, 2] - color[:, :, :, 1])[:, :, :, None]
    offset = np.log(c[:, :, :, 2:3].clip(8) / c[:, :, :, 1:2].clip(8))
    absolute = (K @ (mass * (offset - 0.31) * 8)) / avg[:, :, :, 3:4].clip(0.06)
    zones = np.concatenate(
        [color, delta, absolute, avg[:, :, :, 3:4], avg[:, :, :, 5:]], -1
    )
    valid = (x[:, IX, 140:141] > 0).astype("f")
    aux = np.concatenate(
        [
            drift[:, :, 0] * 10,
            x[:, IX, 132:137],
            x[:, IX, 145:146],
            x[:, IX, 140:141] / 8,
            (support[:, :, 0].min(2, keepdims=True) / 8),
            valid,
        ],
        -1,
    )
    out = np.concatenate([zones.reshape(len(x), N, -1), aux], -1).clip(-6, 6) * valid
    assert out.shape == (len(x), N, F) and np.isfinite(out).all()
    return out.astype("f")


def regional(z):
    x = z[:, :, :81].reshape(len(z), N, 9, 9)
    # La calidad pondera cada sector. Se conservan las zonas sin información con peso cero.
    q = x[:, :, :, 5]
    return x[:, :, :, 3], np.where(q >= 0.10, q, 0)


def average(z):
    a, w = regional(z)
    return (a * w).sum(2) / w.sum(2).clip(0.1)


def truncate(z, limits):
    return np.where(T[None, :, None] <= np.asarray(limits)[:, None, None] + 1e-5, z, 0)


def trace(x, raw, d):
    ab = fixed(x, raw, d)
    return observations(x, raw, ab), ab

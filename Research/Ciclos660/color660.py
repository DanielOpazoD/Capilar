"""Fusión cromática por toma, sin tiempos de referencia ni etiquetas de contexto.

Se conserva el patrón de las trece zonas de 609 y se estima cuánto de la
media de 654 conviene usar a lo largo de toda la toma. Un solo peso evita
cambios bruscos de método durante la observación.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from selector630 import _walk

WEIGHTS = Path(__file__).with_name("PesosColor660.json")
KNOTS = (0.0, 0.25, 0.5, 0.75, 1.0)
PROFILE = (
    "amp",
    "energy",
    "residual",
    "end",
    "endNorm",
    "axis8",
    "slope",
    "orth",
    "early",
    "mid",
    "curve",
    "turn",
    "onsetRG",
    "onsetBG",
    "onsetG",
    "lateRG",
    "lateBG",
    "lateG",
    "time",
)
OBS = tuple(f"{src}_{k}" for src in ("old", "new", "patch") for k in PROFILE) + (
    "delta",
    "deltaStart",
    "deltaMiddle",
    "deltaEnd",
    "deltaShape",
    "deltaAxis",
    "agreement",
    "spatialOld",
    "spatialNew",
    "spatialGap",
    "rawGapOld",
    "rawGapNew",
    "ringStart",
    "ringLate",
    "ringMove",
    "ringSpread",
    "preNoise",
    "texture",
    "motion",
    "poseSeen",
)
FIELDS = (
    OBS
    + (
        "weight",
        "slope609",
        "slope654",
        "slopeRange",
        "predictedGain",
        "correction",
        "disagreementTime",
    )
    + tuple("hybrid_" + k for k in PROFILE)
)


def norm(x):
    return np.sqrt(np.sum(x * x, axis=-1))


def mae(x):
    return np.mean(abs(x), axis=tuple(range(1, x.ndim)))


def initial(x):
    return x[:, :3].mean(1)


def profile(x):
    ref = initial(x)
    amp = norm(ref)
    level = (x * ref[:, None]).sum(2) / (amp[:, None] ** 2 + 0.001)
    lateral = x - level[:, :, None] * ref[:, None]
    narrow = level[:, :97] <= 0.10
    steady = sum((level[:, i : i + 97] <= 0.10).astype(int) for i in range(5)) >= 4
    crossing = (narrow & steady) & (amp[:, None] > 0.05)
    time = np.where(crossing.any(1), np.argmax(crossing, axis=1) / 10, 10.1)
    return np.column_stack(
        [
            amp,
            mae(x),
            norm(x[:, 88:].mean(1)),
            level[:, 88:].mean(1),
            mae(x[:, 88:]),
            level[:, 78:83].mean(1),
            level[:, 68:78].mean(1) - level[:, 88:].mean(1),
            mae(lateral[:, 70:]),
            level[:, 10:25].mean(1),
            level[:, 40:60].mean(1),
            mae(x[:, 10:] - 2 * x[:, 5:-5] + x[:, :-10]),
            mae(x[:, 1:] - x[:, :-1]),
            ref,
            x[:, 88:].mean(1),
            time,
        ]
    )


def design(old, new, z, q, pos):
    n = len(old)
    if (
        not n
        or old.shape != (n, 101, 13, 3)
        or old.shape != new.shape
        or z.shape != (n, 121, 21, 3)
        or q.shape != (n, 121, 21)
        or pos.shape != (n, 121, 2)
    ):
        raise ValueError("Campos y observaciones incompatibles")
    if not all(np.isfinite(x).all() for x in (old, new, z, q)):
        raise ValueError("Se requiere color y textura finitos")
    a = old.mean(2, dtype=np.float64)
    b = new.mean(2, dtype=np.float64)
    c = z[:, :, :13].mean(2, dtype=np.float64)
    r = z[:, :, 13:].mean(2, dtype=np.float64)
    diff = c - r
    patch = diff[:, 20:] - diff[:, :20].mean(1, keepdims=True)
    ring = r[:, 20:] - r[:, :20].mean(1, keepdims=True)
    delta = b - a
    u, v = initial(a), initial(b)
    sa = old - a[:, :, None]
    sb = new - b[:, :, None]
    seen = np.isfinite(pos).all(2)
    pose = np.where(seen[:, :, None], pos, 0.0).astype(np.float64).clip(-64, 64)
    moved = seen[:, 25:] & seen[:, 20:-5]
    texture = q[:, :, :13].mean(2, dtype=np.float64) - q[:, :, 13:].mean(
        2, dtype=np.float64
    )
    x = np.column_stack(
        [
            profile(a),
            profile(b),
            profile(patch),
            mae(delta),
            mae(delta[:, :6]),
            mae(delta[:, 30:60]),
            mae(delta[:, 85:]),
            mae(delta[:, 5:] - delta[:, :-5]),
            norm(u - v),
            (u * v).sum(1) / (norm(u) * norm(v) + 0.002),
            mae(sa),
            mae(sb),
            mae(sa - sb),
            mae(patch - a),
            mae(patch - b),
            mae(ring[:, :5]),
            mae(ring[:, 85:]),
            mae(ring[:, 5:] - ring[:, :-5]),
            mae(z[:, 20:, 13:] - r[:, 20:, None]),
            mae(diff[:, :20] - diff[:, :20].mean(1, keepdims=True)),
            mae(texture[:, 20:] - texture[:, :20].mean(1, keepdims=True)),
            mae((pose[:, 25:] - pose[:, 20:-5]) * moved[:, :, None]),
            seen.mean(1),
        ]
    )
    if x.shape != (n, len(OBS)) or not np.isfinite(x).all():
        raise ValueError("Descripción cromática incompleta")
    return x, a, delta


@lru_cache(None)
def trees():
    card = json.loads(WEIGHTS.read_bytes())
    if (
        card["version"] != 660
        or tuple(card["fields"]) != OBS
        or tuple(card["knots"]) != KNOTS
        or len(card["trees"]) != len(KNOTS)
    ):
        raise ValueError("Modelo de color incompatible")
    return [
        (
            float(t["base"]),
            int(t["depth"]),
            *(
                np.asarray(t[name], dtype=np.int32)
                for name in ("root", "feat", "l", "r")
            ),
            np.asarray(t["cut"]),
        )
        for t in card["trees"]
    ]


def inverse(gradient):
    """Proyectar el perfil a derivadas monótonas y buscar el mínimo de L1."""
    if (
        gradient.ndim != 2
        or gradient.shape[1] != len(KNOTS)
        or not np.isfinite(gradient).all()
    ):
        raise ValueError("Perfil de pérdida inválido")
    y = np.sort(np.clip(gradient, -1, 1), axis=1)
    # Coste convexo estimado por integración trapezoidal hasta el primer cero.
    left, right = y[:, :-1], y[:, 1:]
    fraction = np.where(
        left >= 0,
        0.0,
        np.where(right <= 0, 1.0, -left / np.maximum(right - left, 1e-9)),
    )
    width = np.diff(KNOTS)
    w = (fraction * width).sum(1)
    gain = -(width * fraction * (left + fraction * (right - left) / 2)).sum(1)
    return w, y, gain


def combine(old, new, z, q, pos):
    x, a, delta = design(old, new, z, q, pos)
    d = np.column_stack([_walk(x, t) for t in trees()])
    w, g, gain = inverse(d)
    offset = delta * w[:, None, None]
    out = old + offset[:, :, None, :]
    time = PROFILE.index("time")
    features = np.column_stack(
        [
            x,
            w,
            g[:, 0],
            g[:, -1],
            g[:, -1] - g[:, 0],
            gain * mae(delta),
            mae(offset),
            abs(x[:, time] - x[:, time + len(PROFILE)]),
            profile(a + offset),
        ]
    )
    if features.shape != (len(old), len(FIELDS)) or not np.isfinite(features).all():
        raise ValueError("Fusión de color incompleta")
    return out, w, features

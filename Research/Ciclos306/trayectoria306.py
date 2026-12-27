"""Trayectorias de 127 muestras agrupadas en 13 zonas y separación de la transformación global."""

from contextlib import contextmanager
from unittest.mock import patch

import numpy as np


@contextmanager
def trace():
    import atlas80
    from atlas181 import M

    frames = []
    # Los lectores anteriores pueden solicitar el mismo registro varias veces.
    # Cada pasada tiene 38 ventanas. Se conserva una sola geometría.
    repeats = []
    original = atlas80.register

    def recorded(first, frame, base, prior, strength):
        xy, q, shift = original(first, frame, base, prior, strength)
        if len(frames) == 39:
            repeats.append(frames.copy())
            frames.clear()
        if not frames:
            frames.append((base, strength))
        frames.append((xy, q))
        return xy, q, shift

    out = {}
    with patch.object(atlas80, "register", recorded):
        yield out
    if not frames:
        return
    if len(frames) != 39:
        raise ValueError("Secuencia de registro incompleta")
    a = np.stack([np.column_stack([xy, q]) for xy, q in frames])
    for previous in repeats:
        np.testing.assert_allclose(
            a, np.stack([np.column_stack([xy, q]) for xy, q in previous]), atol=1.0e-5
        )
    zones = M.T @ a[:, :127]
    out.update(zones=zones, shaft=a[:, 135:])


def decompose(zones, shaft):
    # Ajuste de similitud robusto solo en la falange para no eliminar la deformación local.
    assert zones.shape == (39, 13, 3) and shaft.shape == (39, 15, 3)
    x = shaft[0, :, :2].astype(float)
    y = shaft[:, :, :2].astype(float)
    w0 = 0.05 + np.clip(shaft[:, :, 2], 0, 1)
    w = w0
    for _ in range(3):
        n = w.sum(1, keepdims=True)
        mp = (w @ x) / n
        mq = (w[..., None] * y).sum(1) / n
        u = x[None] - mp[:, None]
        v = y - mq[:, None]
        norm = (w * (u * u).sum(-1)).sum(1).clip(1e-6)
        a = (w * (u * v).sum(-1)).sum(1) / norm
        b = (w * (u[:, :, 0] * v[:, :, 1] - u[:, :, 1] * v[:, :, 0])).sum(1) / norm
        R = np.stack([a, b, -b, a], 1).reshape(-1, 2, 2)
        err = np.linalg.norm(u @ R - v, axis=2)
        w = w0 / np.hypot(1.0, err / 1.5)
    pose = (zones[0, None, :, :2] - mp[:, None]) @ R + mq[:, None]
    residual = zones[:, :, :2] - pose
    return dict(
        pose=pose,
        local=residual,
        scale=np.hypot(a, b),
        angle=np.arctan2(b, a),
        support=(shaft[:, :, 2] > 0.05).sum(1),
        misfit=np.median(err, axis=1),
    )


def sample(path):
    from local142 import registered

    with trace() as result:
        raw, start = registered(path)
    if raw is None:
        return None
    return dict(**result, **decompose(**result), start=start)

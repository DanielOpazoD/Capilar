"""Intervención en albedo. Conserva la geometría, el eje sanguíneo, la cámara y el tiempo."""

from unittest.mock import patch

import centro50
import numpy as np
from banco63 import design
from escena import LIGHT
from fisica import lighting, unit

from trama64 import weave

ARMS = ("original", "liso", "variable")


def arms(name):
    return ("original", "variable", "textura") if name == "trama64" else ARMS


def params(seed, j):
    r = np.random.default_rng([64051, seed, j])
    # Diámetro local nominal de 16 mm en el simulador, sin asignar medida física a las fotos.
    pos = np.clip(r.normal(1.54, 0.169), 1.10, 1.99) * 16.0 - 10.0
    strength = r.uniform(0.025, 0.08) if r.random() < 0.16 else r.uniform(0.135, 0.36)
    width = r.uniform(0.27, 0.58)
    tilt = r.uniform(-0.22, 0.22)
    arc = r.uniform(-0.035, 0.040)
    phase = r.uniform(0, 2 * np.pi)
    multi = r.choice([0, 1, 2], p=[0.45, 0.44, 0.11])
    lines = [(0.0, 1.0, 1.0)] + [
        (sgn * r.uniform(0.77, 1.7), r.uniform(0.26, 0.76), r.uniform(0.58, 1.0))
        for sgn in (1, -1)[:multi]
    ]
    return pos, strength, width, tilt, arc, phase, lines, r.uniform(27.0, 34.0)


def scene(name, seed, arm):
    assert arm in (*ARMS, "textura")
    original = centro50.original
    record = []

    def palette(d, center, rot, pigment, sat, delta):
        dep, p, norm, color, flash, w = original(d, center, rot, pigment, sat, delta)
        pos, alpha, sigma, slope, curve, phase, lines, second = params(seed, len(record))
        mid = 14.0 if arm == "original" else pos + 0.1 * np.sin(phase)
        record.append((np.asarray(center), rot, mid))
        if arm != "original":
            valid = np.isfinite(dep)
            x, y, _ = p[valid].T
            fixed = 0.19 * sum(
                np.exp(-(((y - k - 0.04 * x * x) / 0.22) ** 2)) for k in (14.0, 15.2, 31.0)
            )
            ridge = np.sin(13 * np.hypot(x + 0.7, 0.72 * (y - 1)) + 0.6 * np.sin(x))
            losses = np.zeros_like(fixed)
            if arm in ("variable", "textura"):
                centerline = pos + slope * x + curve * x * x + 0.10 * np.sin(phase + 0.64 * x)
                visibility = 0.82 + 0.18 * np.cos(x * 0.6 + phase)
                for loc, factor, s in lines:
                    losses += (
                        alpha
                        * factor
                        * visibility
                        * np.exp(-(((y - centerline - loc) / (s * sigma)) ** 2))
                    )
                losses += (
                    alpha
                    * 0.83
                    * np.exp(
                        -(((y - second + x * slope - curve * x * x) / (0.34 + sigma * 0.3)) ** 2)
                    )
                )
                losses = np.minimum(losses, 0.49)
            smooth = 0.99 + 0.022 * ridge
            ratio = (smooth - losses) / (smooth - fixed)
            if arm == "textura":
                ratio *= weave(x, y, seed, len(record) - 1)
            # El albedo modula el componente difuso, nunca la reflexión especular.
            _, sh, _ = lighting(norm[valid], -unit(d[valid]), LIGHT)
            shine = 0.052 * sh[:, None]
            c = color.copy()
            c[0] = shine + (color[0] - shine) * ratio[:, None]
            c[1:] = color[1:] * ratio[None, :, None]
            color = c
        return dep, p, norm, color, flash, w

    with patch.object(centro50, "original", palette):
        cfg, h = design(name, seed)
    assert len(record) == h.n
    center, rot, mid = record[h.target]

    def project(v):
        p = center + rot @ np.asarray(v)
        return (p[:2] * 3 * cfg["width"] / p[2] + [cfg["width"] / 2, cfg["width"] * 8 / 9]) - 0.5

    top = project([0.0, -10.0, 0.0])
    ref = project([0.0, mid, -6.6])
    h.ref64 = dict(
        tip=top,
        base=project([0.0, 14.0, 0.0]),
        mark=ref,
        width=float(np.linalg.norm(project([-8.0, 4.0, 0.0]) - project([8.0, 4.0, 0.0]))),
    )
    return cfg, h

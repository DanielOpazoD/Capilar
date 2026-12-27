"""Malla fija en coordenadas de material. El estimador temporal no puede mover el centro."""

import numpy as np
import cv2 as cv
from sensor534 import W, H, anchor
from malla535 import mesh, GRID, OFF, LENGTH
from tejido529 import texture
from trayecto540 import trajectory
from contacto541 import locate
from identidad538 import identity

D = 147


def sample(native, f, t):
    views, i, j, quality = trajectory(f, t)
    x, y, confidence, second = locate(views)
    _, _, u, v, prior, _ = anchor(f, t)
    b, g, red = cv.blur(f[j], (3, 3)).astype("f").transpose(2, 0, 1)
    skin = (
        (red > g * 1.045) & (red > b * 1.05) & (red > 42) & (g - b < 0.36 * red)
    ).astype("uint8")
    dist = cv.distanceTransform(
        cv.morphologyEx(skin, cv.MORPH_CLOSE, np.ones((3, 3), "uint8")), cv.DIST_L2, 5
    )
    crop = dist[max(0, int(y) - 4) : int(y) + 9, max(0, int(x) - 4) : int(x) + 5]
    r = float(np.clip(crop.max(), 10, 21))
    # El tamaño del pulpejo ajusta la malla, no su identidad.
    gap = np.hypot(x - u, y - v) / r
    info = dict(
        onset=float(t[i]),
        center=[x / W, y / H],
        rad=r / W,
        quality=quality,
        confidence=confidence,
        second=second,
        prior=[u / W, v / H],
    )
    veto = identity(f, t, info)
    info["veto"] = veto["veto"]
    grid = GRID * r + np.array([x, y], "f")
    points = np.array(
        [
            (x + a * r, y + b * r)
            for a in np.linspace(-1, 1, 7)
            for b in np.linspace(-0.92, 1.95, 8)
        ],
        "f",
    )
    points = points[(points[:, 0] > 1) & (points[:, 0] < W - 2)]
    weights = np.exp(-np.square((grid[:, None] - points[None]) / r).sum(2) / 0.43)
    ref = texture(f[j])
    scale = np.array([native[0].shape[1] / W, native[0].shape[0] / H], "f")
    a = np.zeros((LENGTH, D), "f")
    coords = np.zeros((LENGTH, 25, 2), "f")
    for k in range(i + 1, len(t)):
        elapsed = t[k] - t[i]
        idx = round(elapsed * 30) - 7
        if idx < 0:
            continue
        if idx >= LENGTH:
            break
        delta, stats = mesh(ref, texture(f[k]), points, weights, r)
        centers = grid + delta
        coords[idx] = centers[:25]
        xy = ((centers[:, None, :] + OFF * r + 0.5) * scale - 0.5).astype("f")
        patch = cv.remap(
            native[k], xy, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
        ).astype("f")
        bg = (
            (patch[:, :, :2].max(-1) < 250)
            & (patch[:, :, :2].min(-1) > 9)
            & (xy[:, :, 0] > 0)
            & (xy[:, :, 0] < native[k].shape[1] - 1)
        )
        valid = bg & (patch[:, :, 2] < 250) & (patch[:, :, 2] > 9)
        # Conservar las mismas posiciones incluso si se recorta el canal rojo.
        a[idx, :99] = patch.mean(1).ravel()
        a[idx, 99:132] = valid.mean(1)
        a[idx, 132:137] = stats
        a[idx, 137:140] = patch[:25].mean((0, 1))
        a[idx, 140:] = [
            elapsed,
            confidence,
            second,
            min(gap, 4),
            float(veto["veto"]),
            bg[:25].mean(),
            r / 21,
        ]
    return a, info, coords

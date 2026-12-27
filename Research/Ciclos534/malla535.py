"""Deformación residual por núcleo gaussiano, con traslación global robusta."""

import cv2 as cv
import numpy as np
from sensor534 import anchor, W, H
from tejido529 import texture

GRID = np.array(
    [(u, v) for v in np.linspace(-0.56, 0.56, 5) for u in np.linspace(-0.56, 0.56, 5)]
    + [(u, v) for v in (1.3, 1.72) for u in (-0.45, -0.15, 0.15, 0.45)],
    "f",
)
LENGTH = 144
D = 141
OFF = np.array([(u, v) for u in range(-2, 3) for v in range(-2, 3)], "f") * 0.055


def mesh(ref, new, points, weights, r):
    kw = dict(winSize=(13, 13), maxLevel=2, minEigThreshold=0.00004)
    nxt, ok, _ = cv.calcOpticalFlowPyrLK(ref, new, points, None, **kw)
    back, ok2, _ = cv.calcOpticalFlowPyrLK(new, ref, nxt, None, **kw)
    err = np.linalg.norm(back - points, axis=1)
    shifts = nxt - points
    good = (
        (ok[:, 0] * ok2[:, 0] > 0)
        & (err < 1.5)
        & (np.linalg.norm(shifts, axis=1) < 1.45 * r)
    )
    if good.sum() < 5:
        return np.zeros((33, 2), "f"), [0.0, 1.0, 0.0, 0.0, 0.0]
    base = np.median(shifts[good], 0)
    scatter = np.linalg.norm(shifts - base, axis=1)
    confidence = good / (1 + (scatter / (0.22 * r)) ** 2 + err**2)
    w = weights * confidence
    delta = (w @ (shifts - base)) / (w.sum(1, keepdims=True) + 1.5)
    return base + delta, [
        float(np.mean(good & (scatter < 0.2 * r))),
        float(np.median(scatter[good]) / r),
        *list(base / r),
        float(np.mean(abs(delta)) / r),
    ]


def sample(native, f, t):
    i, j, x, y, r, quality = anchor(f, t)
    ref = texture(f[j])
    grid = GRID * r + np.array([x, y], "f")
    points = np.array(
        [
            (x + u * r, y + v * r)
            for u in np.linspace(-1, 1, 7)
            for v in np.linspace(-0.92, 1.95, 8)
        ],
        "f",
    )
    points = points[(points[:, 0] > 1) & (points[:, 0] < W - 2)]
    weights = np.exp(-np.square((grid[:, None] - points[None]) / r).sum(2) / 0.43)
    scale = np.array([native[0].shape[1] / W, native[0].shape[0] / H], "f")
    a = np.zeros((LENGTH, D), "f")
    for k in range(i + 1, len(t)):
        elapsed = t[k] - t[i]
        idx = round(elapsed * 30) - 7
        if idx < 0:
            continue
        if idx >= LENGTH:
            break
        delta, stats = mesh(ref, texture(f[k]), points, weights, r)
        centers = grid + delta
        xy = ((centers[:, None, :] + OFF * r + 0.5) * scale - 0.5).astype("f")
        patch = cv.remap(
            native[k], xy, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
        ).astype("f")
        valid = (
            (patch.max(-1) < 250)
            & (patch.min(-1) > 9)
            & (xy[:, :, 0] > 0)
            & (xy[:, :, 0] < native[k].shape[1] - 1)
        )
        rate = valid.mean(1)
        # Recuperar el color de los píxeles no recortados, conservar la máscara en todas las celdas.
        rgb = (patch * valid[:, :, None]).sum(1) / np.maximum(
            valid.sum(1, keepdims=True), 1
        )
        rgb[rate < 0.12] = patch[rate < 0.12].mean(1)
        a[idx, :99] = rgb.ravel()
        a[idx, 99:132] = rate
        a[idx, 132:137] = stats
        a[idx, 137:140] = patch[:25].mean((0, 1))
        a[idx, 140] = elapsed
    return a, dict(
        onset=float(t[i]),
        quality=float(quality),
        center=[x / W, y / H],
        rad=r / W,
        native=native[0].shape[1],
    )

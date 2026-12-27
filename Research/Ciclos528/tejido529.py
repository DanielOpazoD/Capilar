"""Seguimiento relativo a un fotograma común, sin acumular traslaciones."""

import cv2 as cv
import numpy as np
from optica528 import locate, release, W, H

TIMES = 0.30 + np.arange(19) * 0.10
GRID = np.array(
    [(a, b) for b in (-0.44, 0, 0.44) for a in (-0.42, 0, 0.42)]
    + [(a, b) for b in (1.37, 1.89) for a in (-0.31, 0.31)],
    "f",
)


def texture(a):
    g = cv.cvtColor(a, cv.COLOR_BGR2GRAY)
    return cv.addWeighted(g, 1.65, cv.GaussianBlur(g, (0, 0), 2), -1.0, 40)


def track(ref, new, pts, r):
    kw = dict(winSize=(13, 13), maxLevel=2, minEigThreshold=0.00005)
    q, ok, _ = cv.calcOpticalFlowPyrLK(ref, new, pts, None, **kw)
    back, ok2, _ = cv.calcOpticalFlowPyrLK(new, ref, q, None, **kw)
    norm = lambda a: np.linalg.norm(a, axis=-1)
    good = (
        (ok[:, 0] * ok2[:, 0] > 0)
        & (norm(back - pts) < 1.35)
        & (norm(q - pts) < 1.2 * r)
    )
    if good.sum() < 4:
        return np.zeros(2, "f"), 0.0, 1.0
    delta = (q - pts)[good]
    translation = np.median(delta, 0)
    err = norm(delta - translation)
    return translation, float((err < 2).sum() / len(pts)), float(np.median(err) / r)


def sample(f, t):
    i, quality, _ = release(f, t)
    j, x, y, r, left, end = locate(f, t, i)
    ref = texture(f[j])
    pts = np.array(
        [
            (x + a * r, y + b * r)
            for a in np.linspace(-1, 1, 7)
            for b in np.linspace(-0.8, 2, 8)
        ],
        "f",
    )
    pts = pts[(pts[:, 0] > 1) & (pts[:, 0] < W - 2)]
    out = []
    for dt in TIMES:
        k = int(np.argmin(abs(t - t[i] - dt)))
        if t[k] - t[i] < dt - 0.024 or abs(t[k] - t[i] - dt) > 0.049:
            out.append(np.zeros(44))
            continue
        d, frac, err = track(ref, texture(f[k]), pts, r)
        xy = GRID * r + np.array([x, y], "f") + d
        color = cv.blur(f[k].astype("f"), (max(3, round(0.18 * r) * 2 + 1),) * 2)
        patch = cv.remap(
            color, xy[:, None, :], None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
        )[:, 0]
        out.append(np.r_[patch.flatten(), frac, err, d / r, 1])
    a = np.asarray(out, "f")
    return a, dict(
        onset=float(t[i]),
        post=float(t[-1] - t[i]),
        center=[x / W, y / H],
        radius=r / W,
        left=left,
        end=end,
        quality=quality,
    )

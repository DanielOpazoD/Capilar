"""Intervención pareada. El bloque de reposo se entrega aparte al lector. Solo corrobora."""

import cv2 as cv
import numpy as np
from tejido529 import texture, track, GRID, W, H


def compare(frames, z):
    x, y = np.array(z["center"]) * [W, H]
    r = W * z["radius"]
    ref = texture(frames[-1])
    pts = np.array(
        [
            (x + a * r, y + b * r)
            for a in np.linspace(-1, 1, 7)
            for b in np.linspace(-0.8, 2, 8)
        ],
        "f",
    )
    pts = pts[(pts[:, 0] > 1) & (pts[:, 0] < W - 2)]
    rows = []
    for k in [0, 3, 6, 9, 12, 15, -1]:
        d, frac, err = track(ref, texture(frames[k]), pts, r)
        xy = GRID * r + np.array([x, y], "f") + d
        color = cv.blur(frames[k].astype("f"), (max(3, round(0.18 * r) * 2 + 1),) * 2)
        patch = cv.remap(
            color, xy[:, None, :], None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
        )[:, 0]
        rows.append(np.r_[patch.flatten(), frac, err])
    return np.array(rows, "f")


def check(rest):
    c = rest[:, :39].reshape(-1, 13, 3).clip(6)
    z = np.log(c[:, :, 1] / c[:, :, 2])
    z -= np.median(z[:, 9:], 1)[:, None]
    d = z[-1, :9] - np.median(z[:-1, :9], 0)
    return dict(
        back=float(np.median(rest[:-1, 39])),
        residual=float(np.median(d)),
        dispersion=float(np.median(abs(d - np.median(d)))),
        spread=float(np.std(np.median(z[:-1, :9], 1))),
    )

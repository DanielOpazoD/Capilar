"""Veto de contradicción anatómica para operadores de color diferenciado."""

import cv2 as cv
import numpy as np
from sensor534 import W, H


def identity(f, t, m):
    onset = m["onset"]
    if onset < 0.35 or t[-1] - onset < 0.7:
        return dict(veto=False)

    def frame(dt):
        return f[np.argmin(abs(t - onset - dt))].astype("f")

    def color(a):
        b, g, r = a.transpose(2, 0, 1)
        return (np.maximum(b, g) - r > 18) & (np.maximum(b, g) > 50)

    a = frame(-0.14)
    mask = (color(a) & ~color(frame(0.60))).astype("uint8")
    mask[:15] = 0
    mask[105:] = 0
    mask = cv.morphologyEx(mask, cv.MORPH_OPEN, np.ones((3, 3), "uint8"))
    n, lbl, stats, _ = cv.connectedComponentsWithStats(mask)
    if n < 2:
        return dict(veto=False)
    k = 1 + np.argmax(stats[1:, 4])
    x, y, w, h, size = stats[k]
    if size < 200 or w < 22 or h < 10:
        return dict(veto=False)
    ys, xs = np.where(lbl == k)
    # Inferir el lado de salida comparando la posición del guante antes y durante la retirada.
    later = color(frame(0.18)) & ~color(frame(0.60))
    later[:15] = False
    later[105:] = False
    if x > 5 and x + w >= W - 4:
        right = True
    elif x <= 5 and x + w < W - 4:
        right = False
    elif later.sum() > 45 and abs(np.where(later)[1].mean() - xs.mean()) > 5:
        right = bool(np.where(later)[1].mean() > xs.mean())
    else:
        return dict(veto=False)
    radius = float(np.clip(np.percentile(np.bincount(xs), 90) / 2, 6, 23))
    tip = x + radius if right else x + w - 1 - radius
    gap = float(abs(tip - W * m["center"][0]) / max(radius, W * m["rad"]))
    return dict(veto=gap > 1.35, gap=gap, tip=float(tip / W), right=right)

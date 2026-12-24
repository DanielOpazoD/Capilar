"""Forma de la oclusión y sentido de descubrimiento medidos en el marco de reposo."""

import cv2 as cv
import numpy as np


def footprint(rest, frames, times):
    pre = frames[:3].mean(0)
    ref = cv.GaussianBlur(rest, (7, 7), 1.3).astype("f")
    base = cv.GaussianBlur(pre, (7, 7), 1.3)
    delta = base - ref
    delta -= np.median(delta[::4, ::4], axis=(0, 1))
    contrast = np.max(np.abs(delta), 2)
    # Cerrar pequeñas discontinuidades de piel sobre piel.
    active = (contrast > 17).astype("u1")
    active = cv.morphologyEx(active, cv.MORPH_OPEN, np.ones((5, 5), "u1"))
    active = cv.morphologyEx(active, cv.MORPH_CLOSE, np.ones((9, 9), "u1"))
    n, labels, stats, _ = cv.connectedComponentsWithStats(active)
    if n < 2:
        return
    i = 1 + int(stats[1:, cv.CC_STAT_AREA].argmax())
    if stats[i, cv.CC_STAT_AREA] < 220:
        return
    mask = labels == i
    xy = np.argwhere(mask)[:, ::-1].astype(float)
    mid = xy.mean(0)
    val, vec = np.linalg.eigh(np.cov(xy.T))
    axis = vec[:, 1]
    cross = vec[:, 0]
    if val[-1] < 120:
        return
    a = base[mask]
    scale = contrast[mask]
    onset = np.full(len(a), times[-1])
    # Inferir la dirección de retirada a partir de cuándo se descubre cada píxel.
    for frame, t in zip(frames[3:], times[3:]):
        z = cv.GaussianBlur(frame, (7, 7), 1.3)[mask].astype("f")
        changed = np.max(abs(z - a), 1) > np.maximum(0.40 * scale, 11)
        onset[changed] = np.minimum(onset[changed], t)
    dist = (xy - mid) @ axis
    good = scale >= 22
    if good.sum() < 100:
        return
    d = np.percentile(dist[good], [20, 80])
    dt = np.mean(onset[good & (dist >= d[1])]) - np.mean(onset[good & (dist <= d[0])])
    edge = np.minimum(xy[:, 0], mask.shape[1] - 1 - xy[:, 0])
    edge = np.minimum(edge, np.minimum(xy[:, 1], mask.shape[0] - 1 - xy[:, 1]))
    near_edge = np.mean(edge[dist < d[0]] < 3) - np.mean(edge[dist > d[1]] < 3)
    if dt - 0.4 * near_edge < 0:
        dt = -dt
        dist = -dist
        axis = -axis
    w = (xy - mid) @ cross
    rad = float(np.clip((np.percentile(w, 95) - np.percentile(w, 5)) / 0.9 / 2, 8, 36))
    p = np.percentile(dist, 0.4)
    cap = dist <= p + 1.9 * rad
    tip = mid + (p + 0.91 * rad) * axis + np.median(w[cap]) * cross
    return dict(
        mask=mask,
        tip=tip,
        radius=rad,
        dt=float(dt),
        direction=axis,
        elongation=float(np.sqrt(val[1] / max(0.1, val[0]))),
        area=int(mask.sum()),
    )

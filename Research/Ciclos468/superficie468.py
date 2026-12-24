"""Huella en el plano de reposo. Ninguna etiqueta de la escena interviene aquí."""

import cv2 as cv
import numpy as np
import centro462
import reposo463 as light
from rastreo459 import texture, warp, norm, TIMES

N = 7
OFF = np.array([(x, y) for y in range(-15, 16, 5) for x in range(-15, 16, 5)], float)
PIX = np.array([(x, y) for y in range(-2, 3) for x in range(-2, 3)], float)
DIST = norm(OFF[:, None] - OFF[None, :])
KERNEL = np.exp(-0.5 * (DIST / 5) ** 2)
KERNEL /= KERNEL.sum(1, keepdims=True)


def blank(reason):
    return dict(
        score=None,
        support=0.0,
        area=0.0,
        stretch=None,
        coherence=None,
        centroid=None,
        reason=reason,
        times=TIMES.tolist(),
        zones=[],
    )


def mesh(samples, frame):
    """Interpolación suave del residuo local, anclada al campo afín de 462."""
    rest = samples["rest"]
    ref = samples["anchor"] + OFF @ frame
    affine = samples["affine"]
    target = samples["centers"][:, None, :] + (OFF @ frame) @ affine
    pos = np.ascontiguousarray(ref, dtype="f")
    src = texture(rest[..., 2])
    local = np.zeros_like(target)
    reliability = np.zeros(target.shape[:2])
    for k, img in enumerate(samples["frames"]):
        if not samples["valid"][k]:
            continue
        q, w, good = warp(src, texture(img[..., 2]), pos)
        if not good:
            continue
        diff = q - target[k]
        w = w / (1 + (norm(diff) / 1.5) ** 2)
        # No desplazar todo el campo cuando se aleja el seguimiento de contorno.
        residual = KERNEL @ (w[:, None] * diff)
        local[k] = residual / (0.35 + (KERNEL @ w)[:, None])
        reliability[k] = KERNEL @ w
    current = target + local
    rx = current.reshape(-1, N, N, 2)
    dy, dx = np.gradient(rx, 5.0, axis=(1, 2))
    area = (dx[..., 0] * dy[..., 1] - dx[..., 1] * dy[..., 0]).reshape(-1, N * N)
    return ref, current, reliability, area


def sample(img, points):
    b = cv.remap(img.astype("f"), points.astype("f"), None, cv.INTER_LINEAR)
    return b.mean(axis=1, dtype=float)


def points(s, direction, ref, current):
    frame = np.array([direction[::-1] * [1, -1], direction])
    grid = PIX @ frame
    outer = light.zones(direction)[9:]
    before = sample(s["rest"], np.vstack((ref[:, None] + grid, s["anchor"] + outer)))
    after = []
    for im, xy, c, a in zip(
        s["frames"], current, s["centers"], s["affine"], strict=True
    ):
        after.append(sample(im, np.vstack((xy[:, None] + grid @ a, c + outer @ a))))
    return before, np.stack(after)


def reference(before, after, base, s):
    d = 100 * np.log((after + 0.5) / (before + 0.5))
    signal = 0.75 * d[..., 1] + 0.25 * d[..., 0] - d[..., 2]
    good = (
        light.skin(before, base)[None]
        & s["valid"][:, None]
        & (after.min(-1) > 14)
        & (after.max(-1) < 249)
        & (abs(d[..., 2]) < 30)
    )
    remote = (good[:, 49:] & light.skin(after[:, 49:], base)).reshape(-1, 4, 9)
    values = signal[:, 49:].reshape(-1, 4, 9)
    med = np.ma.median(np.ma.array(values, mask=~remote), axis=2).filled(0)
    usable = remote.sum(-1) >= 3
    drift = np.ma.median(np.ma.array(med, mask=~usable), axis=1).filled(0)
    return signal[:, :49], good[:, :49], drift, usable.sum(-1)


def connected(strength, possible):
    """Seleccionar el componente central solo por su blanqueamiento inicial."""
    inner = norm(OFF) <= 7.1
    if (inner & possible).sum() < 3:
        return np.zeros(49, bool)
    peak = np.median(strength[inner & possible])
    if peak < 2.0:
        return np.zeros(49, bool)
    mask = possible & (strength >= max(2.0, 0.28 * peak))
    _, labels = cv.connectedComponents(mask.reshape(N, N).astype("u1"), connectivity=4)
    lab = labels.ravel()
    pool = lab[inner & mask]
    if len(pool) < 3:
        return np.zeros(49, bool)
    pick = np.bincount(pool).argmax()
    return lab == pick


def curve(values, keep):
    return [
        round(float(v), 6) if ok else None for v, ok in zip(values, keep, strict=True)
    ]


def estimate(s):
    if s is None or not s["valid"][0]:
        return blank("sin región inicial")
    result = light.axis(s["rest"], s["anchor"])
    if result is None:
        return blank("falange sin continuidad")
    direction, base = result
    frame = np.array([direction[::-1] * [1, -1], direction])
    ref, loc, rel, area = mesh(s, frame)
    before, after = points(s, direction, ref, loc)
    raw, good, drift, witnesses = reference(before, after, base, s)
    good &= (area > 0.5) & (area < 2) & (witnesses[:, None] >= 2)
    good &= (norm(OFF) <= 18)[None]
    corr = raw - drift[:, None]
    strength = corr[0]
    mask = connected(strength, good[0])
    if mask.sum() < 3:
        return blank("sin huella central")
    idx = np.flatnonzero(mask)
    # Fijar origen y peso en el primer instante. Las pérdidas posteriores se enmascaran.
    geom = 0.45 + 0.55 * rel[:, idx].clip(0, 1)
    weight = strength[idx] * geom[0]
    weight /= weight.sum()
    centroid = weight @ ref[idx]
    zones = []
    ratio = corr[:, idx] / strength[idx]
    present = good[:, idx]
    support = float((present @ weight).mean())
    for j, i in enumerate(idx):
        use = good[:, i]
        zones.append(
            dict(
                id=int(i),
                xy=ref[i].tolist(),
                weight=float(weight[j]),
                strength=float(strength[i]),
                score=float((geom[:, j] * use).mean()),
                support=float(use.mean()),
                curve=curve(ratio[:, j], use),
                raw=curve(raw[:, i] / strength[i], use),
            )
        )
    deviation = np.ma.array(ratio, mask=~present)
    residual = np.ma.abs(deviation - np.ma.median(deviation, axis=1)[:, None])
    coherence = float(1 / (1 + (np.ma.median(residual) / 0.08) ** 2))
    stretch = float(np.median(abs(area[:, idx][present] - 1)))
    score = float(
        support
        * coherence
        * min(1, len(idx) / 9)
        * min(1, np.median(strength[idx]) / 7)
    )
    return dict(
        score=score,
        support=support,
        area=float(len(idx) * 25),
        stretch=stretch,
        coherence=coherence,
        centroid=centroid.tolist(),
        reason="huella estimada",
        times=TIMES.tolist(),
        zones=zones,
    )


def combine(summary, samples):
    return dict(
        center=dict(summary, rest=light.estimate(samples)), surface=estimate(samples)
    )


def predict(path, capture=None):
    return combine(*centro462.extract(path, capture))

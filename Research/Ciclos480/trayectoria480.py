"""Localización ciega por oclusión, textura de la falange y contraste inicial."""

import cv2 as cv
import numpy as np
from contacto474 import decode, TIMES
from huella481 import footprint
from rastreo459 import SIZE, register, texture

GRID = np.stack(np.meshgrid(np.arange(-28, 29), np.arange(-28, 29)), axis=-1).astype(
    "f"
)
DIST = np.linalg.norm(GRID, axis=-1)


def missing(reason):
    return dict(
        score=None,
        anchor=None,
        distance=None,
        tip=None,
        blanch=None,
        coverage=None,
        direction=None,
        area=None,
        reason=reason,
        trajectory=[],
        support=0.0,
        times=[],
        radius=None,
        priorDistance=None,
        dt=None,
        elongation=None,
        occlusionArea=None,
        registered=[],
    )


def stabilize(rest, frames):
    # El soporte del registro incluye múltiples contornos. No exigir que el parche ocluido sea visible.
    ref = rest[..., 2]
    points = cv.goodFeaturesToTrack(ref, 90, 0.002, 7, blockSize=5)
    current = []
    affines = []
    registered = []
    for f in frames:
        mat = np.eye(2, 3, dtype="f")
        ok = False
        if points is not None and len(points) >= 7:
            p, s, e = cv.calcOpticalFlowPyrLK(
                ref, f[..., 2], points, None, winSize=(17, 17), maxLevel=2
            )
            keep = (
                (s[:, 0] > 0)
                & (e[:, 0] < 12)
                & (np.linalg.norm(p[:, 0] - points[:, 0], axis=1) < 23)
            )
            if keep.sum() >= 6:
                m, s = cv.estimateAffinePartial2D(
                    points[keep], p[keep], ransacReprojThreshold=1.7, maxIters=80
                )
                if (
                    m is not None
                    and s.sum() >= max(6, 0.4 * keep.sum())
                    and 0.81 < np.linalg.det(m[:, :2]) < 1.21
                ):
                    mat = m.astype("f")
                    ok = True
        affines.append(mat)
        registered.append(ok)
        current.append(
            cv.warpAffine(
                f,
                mat,
                SIZE,
                flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP,
                borderMode=cv.BORDER_REPLICATE,
            )
        )
    return np.array(current), np.array(affines), registered


def local(rest, frames, point, backup):
    src = texture(rest[..., 2])
    matches = []
    for f in frames[-3:]:
        r = register(rest[..., 2], f[..., 2], point, src)
        if r["valid"][0] and r["valid"].sum() >= 7:
            matches.append((f, r["xy"][0], r["confidence"].mean()))
    fallback = len(matches) < 2
    if fallback:
        matches = [(f, point, 0.0) for f, good in backup if good]
        if len(matches) < 2:
            return None

    def sample(im, xy):
        bgr = cv.remap(
            im.astype("f"),
            xy + GRID,
            None,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_CONSTANT,
        )
        return cv.GaussianBlur(bgr, (7, 7), 1.3)

    b = sample(rest, point)
    z = np.stack([sample(f, xy) for f, xy, _ in matches]).mean(0)
    delta = 100 * np.log((z + 0.5) / (b + 0.5))
    chrom = 0.75 * delta[..., 1] + 0.25 * delta[..., 0] - delta[..., 2]
    skin = (
        (b[..., 2] > b[..., 1] * 1.03)
        & (b[..., 2] > b[..., 0] * 1.03)
        & (b.min(2) > 12)
        & (z.max(2) < 248)
        & (abs(delta[..., 2]) < 24)
    )
    ring = skin & (DIST > 23)
    if ring.sum() < 40 or (skin & (DIST < 10)).sum() < 90:
        return None
    rel = chrom - np.median(chrom[ring])
    strength = float(np.median(rel[skin & (DIST <= 9)]))
    weight = np.clip(rel - 1.5, 0, 36) * skin * (DIST <= 21)
    if weight.sum() < 5:
        weight = (DIST <= 4).astype("f")
    shift = (weight[..., None] * GRID).sum((0, 1)) / weight.sum()
    return dict(
        shift=shift,
        strength=strength,
        support=float(np.mean([v[2] for v in matches])),
        fallback=fallback,
    )


def observe(rest, frames, center):
    aligned, aff, registered = stabilize(rest, frames)
    oc = footprint(rest, aligned, TIMES)
    if not oc:
        return missing("sin huella")
    tip = oc["tip"]
    prev = center.get("anchor")
    sep = None if prev is None else float(np.linalg.norm(np.array(prev) - tip))
    seed = tip if sep is None or sep > 24 else np.array(prev)
    seed = np.clip(seed, 7, np.array(SIZE) - 8).astype("f")
    backup = list(zip(aligned[-3:], registered[-3:]))
    data = local(rest, frames, seed, backup)
    if not data:
        return missing("registro incompleto")
    # No sustituir un candidato distante sólo por la forma del dedo que se retira.
    if sep is not None and sep > 24:
        prior = local(rest, frames, np.array(prev, dtype="f"), backup)
        if prior and prior["strength"] > data["strength"]:
            data = prior
            seed = np.array(prev, dtype="f")
    shift = data["shift"] * 0.8
    strength = data["strength"]
    init = seed + shift if strength > 3 else seed
    anchor = np.clip(init, 7, np.array(SIZE) - 8)
    if np.linalg.norm(anchor - tip) > 28:
        return missing("objetivo y oclusión discordantes")
    radius = oc["radius"]
    disk = DIST <= min(12, radius * 0.6)
    visibility = cv.remap(
        oc["mask"].astype("f"), (GRID + anchor).astype("f"), None, cv.INTER_LINEAR
    )
    coverage = float(visibility[disk].mean())
    distance = float(np.linalg.norm(anchor - tip))
    # Aproximación de superficie sobre piel visible en reposo, en píxeles cuadrados.
    base = cv.remap(rest, (GRID + anchor).astype("f"), None, cv.INTER_LINEAR)
    skin = (
        (base[..., 2] > base[..., 1] * 1.03)
        & (base[..., 2] > base[..., 0] * 1.03)
        & (base.min(2) > 12)
    )
    area = int(np.sum((visibility > 0.5) & skin & (DIST <= min(radius, 22))))
    score = (
        coverage
        * np.exp(-0.5 * (distance / (radius * 0.9)) ** 2)
        * (0.65 + 0.35 * data["support"])
    )
    return dict(
        score=float(score),
        anchor=anchor.tolist(),
        blanch=strength,
        distance=distance,
        priorDistance=sep,
        tip=tip.tolist(),
        radius=radius,
        coverage=coverage,
        direction=oc["direction"].tolist(),
        area=area,
        occlusionArea=oc["area"],
        registered=registered,
        times=TIMES.tolist(),
        support=data["support"],
        dt=oc["dt"],
        elongation=oc["elongation"],
        reason="huella por contexto" if data["fallback"] else "huella",
        trajectory=(aff @ np.r_[anchor, 1.0]).tolist(),
    )


def predict(path, origin, center):
    src = decode(path, origin)
    if src is None:
        return missing("captura incompleta")
    return observe(*src, center)

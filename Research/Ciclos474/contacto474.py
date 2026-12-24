"""Correspondencia entre oclusión, retirada y pulpejo en coordenadas de 144 × 256."""

import cv2 as cv
import numpy as np
from rastreo459 import SIZE, register
from reposo463 import axis, zones, cells

TIMES = np.array(
    [-0.26, -0.16, -0.07, 0.035, 0.085, 0.135, 0.185, 0.235, 0.30, 0.40, 0.50, 0.60]
)
Y, X = np.indices(SIZE[::-1])


def missing(reason):
    return dict(
        score=None,
        coverage=None,
        tip=None,
        distance=None,
        blanch=None,
        support=0.0,
        reason=reason,
    )


def decode(path, origin):
    if origin is None or not 0.65 < origin <= 30.2:
        return None
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        ref = []
        frames = []
        start = None
        while cap.grab():
            stamp = cap.get(cv.CAP_PROP_POS_MSEC) * 0.001
            if start is None:
                start = stamp
            t = stamp - start
            if t > 0.35 and t < origin + TIMES[len(frames)] - 0.016:
                continue
            ok, im = cap.retrieve()
            if not ok:
                return None
            im = cv.resize(im, SIZE, interpolation=cv.INTER_AREA)
            if t <= 0.35:
                ref.append(im)
                continue
            if abs(t - origin - TIMES[len(frames)]) > 0.07:
                return None
            frames.append(im)
            if len(frames) == len(TIMES):
                break
        if len(ref) < 5 or len(frames) != len(TIMES):
            return None
        return np.rint(np.mean(ref, 0)).astype("u1"), np.stack(frames)
    finally:
        cap.release()


def footprint(frames):
    """Buscar la oclusión móvil más grande sin consultar el centro esperado."""
    f = np.stack([cv.GaussianBlur(im, (7, 7), 1.3) for im in frames]).astype("f")
    pre = f[:3].mean(0)
    post = f[-3:].mean(0)
    # Un cambio local debiera superar tanto el ruido basal como una deriva más lenta.
    step = np.max(np.abs(pre - post), axis=2)
    jitter = np.max(np.abs(f[0] - f[2]), axis=2)
    pulse = np.max(np.abs(np.diff(f[2:10], axis=0)), axis=(0, 3))
    visible = (step > np.maximum(14.0, 1.8 * jitter)) & (pulse > 7)
    mask = cv.morphologyEx(visible.astype("u1"), cv.MORPH_OPEN, np.ones((5, 5), "u1"))
    mask = cv.morphologyEx(mask, cv.MORPH_CLOSE, np.ones((9, 9), "u1"))
    n, labels, stats, _ = cv.connectedComponentsWithStats(mask)
    if n < 2:
        return None
    i = 1 + int(stats[1:, cv.CC_STAT_AREA].argmax())
    if stats[i, cv.CC_STAT_AREA] < 220:
        return None
    component = labels == i
    # La punta interior es el extremo que se descubre primero al retirarse el operador.
    xy = np.column_stack([X[component], Y[component]])
    center = xy.mean(0)
    _, vec = np.linalg.eigh(np.cov(xy.T))
    major = vec[:, 1]
    z = (xy - center) @ major
    a, b = np.percentile(z, [2, 98])
    if b - a < 18:
        return None
    edge = np.minimum.reduce(
        [xy[:, 0], SIZE[0] - xy[:, 0] - 1, xy[:, 1], SIZE[1] - xy[:, 1] - 1]
    )
    near = z < a + 0.2 * (b - a)
    far = z > b - 0.2 * (b - a)
    movement = np.max(np.abs(f[4][component] - pre[component]), 1) / np.maximum(
        10.0, step[component]
    )
    value = lambda ids: (
        np.minimum(movement[ids], 1).mean() + min(1.0, np.median(edge[ids]) / 22)
    )
    if value(near) < value(far):
        major = -major
        z = -z
        a, b = -b, -a
    transverse = vec[:, 0]
    w = (xy - center) @ transverse
    radius = np.clip((np.percentile(w, 95) - np.percentile(w, 5)) / 2, 8, 36)
    # Centro del arco distal. Usar anchura transversal local, no el centro de todo el objeto.
    head = z < a + min(2 * radius, 0.65 * (b - a))
    tip = center + (a + 0.92 * radius) * major + np.median(w[head]) * transverse
    return component, tip, radius


def observe(rest, frames, anchor):
    mask = footprint(frames)
    if mask is None:
        return missing("sin oclusión móvil")
    component, tip, radius = mask
    direction = axis(rest, anchor)
    if direction is None:
        return missing("sin eje anatómico")
    # Corroboración por textura en rojo tras la retirada, sin usar la curva de relleno.
    offsets = []
    registered = []
    results = []
    for im in frames[-3:]:
        k = register(rest[..., 2], im[..., 2], anchor)
        if k["valid"][0] and k["valid"].sum() >= 7:
            offsets.append(k["xy"][0])
            registered.append(im)
            results.append(k["confidence"].mean())
    if len(registered) < 2:
        return missing("sin coincidencia tras retirada")
    xy = np.median(offsets, axis=0)
    distance = float(np.linalg.norm(tip - xy))
    # La distancia tolera cambios de escala y desviaciones del tamaño de la uña.
    core = (X - xy[0]) ** 2 + (Y - xy[1]) ** 2 <= min(12.0, radius * 0.6) ** 2
    coverage = float(component[core].mean())
    support = float(np.mean(results))
    proximity = np.exp(-0.5 * (distance / (radius * 0.9)) ** 2)
    score = float(coverage * proximity * (0.65 + 0.35 * support))
    reference, after = cells(
        rest,
        registered,
        anchor,
        np.asarray(offsets),
        np.repeat(np.eye(2)[None], len(offsets), 0),
        zones(direction[0]),
    )
    delta = 100 * np.log((after + 0.5) / (reference + 0.5))
    signal = 0.75 * delta[..., 1] + 0.25 * delta[..., 0] - delta[..., 2]
    ok = (
        (reference.min(1) > 12)
        & (reference.max(1) < 248)
        & (after.min(2) > 12)
        & (after.max(2) < 248)
    )
    # Los testigos deben ser de piel y mantener el registro en el canal rojo.
    ok &= (reference[:, 2] > 1.03 * reference[:, 1]) & (np.abs(delta[..., 2]) < 30)
    residual = []
    for row, v in zip(signal, ok, strict=True):
        if v[:9].sum() >= 5 and v[9:].sum() >= 8:
            residual.append(np.median(row[:9][v[:9]]) - np.median(row[9:][v[9:]]))
    return dict(
        score=score,
        coverage=coverage,
        tip=tip.tolist(),
        distance=distance,
        point=xy.tolist(),
        radius=float(radius),
        blanch=float(np.median(residual)) if residual else None,
        support=support,
        reason="comparación disponible",
    )


def predict(path, origin, center):
    if center.get("anchor") is None:
        return missing("sin centro")
    anchor = np.asarray(center["anchor"], dtype="f")
    if (
        anchor.shape != (2,)
        or not np.isfinite(anchor).all()
        or np.any(anchor < 6)
        or np.any(anchor >= np.array(SIZE) - 6)
    ):
        return missing("centro fuera del cuadro")
    source = decode(path, origin)
    if source is None:
        return missing("video incompleto")
    return observe(*source, anchor)

"""Contraste independiente entre la trayectoria de 67 y el registro local desde reposo."""

import cv2 as cv
import numpy as np

SIZE = (144, 256)
# Trece puntos interiores y 42 puntos auxiliares de contorno y pliegues.
angles = np.arange(8) * np.pi / 4
ring = np.column_stack([np.cos(angles), np.sin(angles)])
INNER = np.vstack([np.zeros((1, 2)), 4.5 * ring[::2], 9 * ring]).astype("f")
AUX = np.array(
    [
        (x, y)
        for x in range(-24, 25, 8)
        for y in range(-32, 33, 8)
        if 13 < np.hypot(x, y) < 33
    ],
    dtype="f",
)
GRID = np.vstack([INNER, AUX]).astype("f")
K = len(INNER)
YY, XX = np.mgrid[-4:5, -4:5]
PATCH = np.column_stack((XX.ravel(), YY.ravel())).astype("f")
SLOTS = np.arange(1, 39, 2)
TIMES = 0.25 + 0.25 * SLOTS


def norm(x):
    return np.linalg.norm(x, axis=-1)


def inside(p, margin=4):
    return ((p >= margin) & (p < np.array(SIZE) - margin)).all(1)


def texture(im):
    # No utilizar la recuperación del canal verde como diana.
    red = cv.GaussianBlur(im.astype("f"), (5, 5), 0.8)
    hi = red - cv.GaussianBlur(red, (13, 13), 2.8)
    return np.clip(86 + 0.36 * red + 4 * hi, 0, 255).astype("u1")


def patches(im, p):
    return cv.remap(
        im,
        (p[:, None, :] + PATCH).astype("f"),
        None,
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REFLECT_101,
    ).astype("f")


def warp(source, image, p):
    """No se consulta la predicción previa ni el estado anterior tras la retirada."""
    options = dict(
        winSize=(19, 19),
        maxLevel=2,
        criteria=(cv.TERM_CRITERIA_EPS | cv.TERM_CRITERIA_COUNT, 14, 0.02),
    )
    fwd, s, e = cv.calcOpticalFlowPyrLK(source, image, p, None, **options)
    back, t, _ = cv.calcOpticalFlowPyrLK(image, source, fwd, None, **options)
    step = fwd - p
    cycle = norm(back - p)
    good = (
        s[:, 0].astype(bool)
        & t[:, 0].astype(bool)
        & inside(p)
        & inside(fwd)
        & (cycle < 2)
        & (norm(step) < 23)
    )
    ok = np.flatnonzero(good)
    if len(ok) < 6:
        return p.copy(), np.zeros(len(p), "f"), False
    # El error de ciclo por sí solo admite coincidencias espurias en oclusiones.
    quality = np.zeros(len(p), "f")
    quality[ok] = 1 / (1 + (cycle[ok] / 0.65) ** 2 + (e[ok, 0] / 11) ** 2)
    step[~good] = 0
    design = np.column_stack((np.ones(len(p)), (p - p[0]) / 16))
    support = design[ok]
    if np.linalg.eigvalsh(support.T @ support)[0] < 1:
        return p.copy(), np.zeros(len(p), "f"), False
    u = np.median(step[ok], axis=0)
    offset = step - u
    residual = norm(offset)
    for d in [3.0, 2.0, 1.4]:
        weight = quality / (1 + (residual / d) ** 2)
        b = design.T * weight
        coeff = np.linalg.solve(b @ design + np.diag([0.02, 1.5, 1.5]), b @ offset)
        affine = design @ coeff
        residual = norm(offset - affine)
    # Las celdas bien determinadas conservan parte de su deformación local.
    shift = affine + u + (offset - affine) * (weight * 0.65)[:, None]
    return (p + shift).astype("f"), weight, bool(weight.sum() >= 4)


def register(rest, frame, center, first=None):
    """Entrada roja de 8 bits, coordenadas en la rejilla 144 por 256."""
    first = texture(rest) if first is None else first
    p = np.ascontiguousarray(center + GRID, dtype="f")
    current = texture(frame)
    q, weights, good = warp(first, current, p)
    # Eliminar la ganancia de luz común sin premiar un cambio cromático.
    a, b = patches(rest, p), patches(frame, q)
    delta = b.mean(1) - a.mean(1)
    outer = (np.arange(len(p)) >= K) & inside(p) & inside(q) & (weights > 0.04)
    gain = np.median(delta[outer]) if outer.sum() >= 4 else 0.0
    error = np.mean(abs((b - a) - gain), axis=1)
    contrast = patches(first, p).std(axis=1)
    corr = (1 / (1 + (error / 7.0) ** 2)) * (0.35 + 0.65 * weights.clip(0, 1))
    valid = inside(p) & inside(q) & (error < 14) & good
    valid &= (weights > 0.04) | ((error < 6) & (contrast > 1.5))
    return dict(
        xy=q[:K],
        valid=valid[:K],
        confidence=(valid * corr)[:K],
        support=int(outer.sum()),
    )


def decode(path, start):
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        clock = None
        refs = []
        images = []
        while cap.grab():
            stamp = cap.get(cv.CAP_PROP_POS_MSEC) * 0.001
            if clock is None:
                clock = stamp
            t = stamp - clock
            ref = t <= 0.35
            if not ref and t < start + TIMES[len(images)] - 0.015:
                continue
            ok, bgr = cap.retrieve()
            if not ok:
                return None
            gray = cv.resize(bgr[:, :, 2], SIZE, interpolation=cv.INTER_AREA)
            if ref:
                refs.append(gray)
            else:
                if abs(t - start - TIMES[len(images)]) > 0.08:
                    return None
                images.append(gray)
                if len(images) == len(TIMES):
                    break
        if len(refs) < 5 or len(images) != len(TIMES):
            return None
        return np.rint(np.mean(refs, 0)).astype("u1"), images
    finally:
        cap.release()


def missing(why):
    return dict(score=None, support=0.0, motion=None, drift=None, reason=why)


def predict(path, capture=None):
    if capture is None:
        from optica342 import capture as observe

        try:
            capture = observe(path)
        except (ValueError, cv.error):
            return missing("sin captura")
    if "reject" in capture:
        return missing("sin trayectoria")
    xy = (np.asarray(capture["center"], "f") + 0.5) * np.array([3.0, 3.2], "f") - 0.5
    start = float(capture["start"])
    if xy.shape != (39, 2) or not np.isfinite(xy).all() or not 0.5 < start < 30.2:
        return missing("coordenadas inválidas")
    source = decode(path, start)
    if source is None:
        return missing("muestreo incompleto")
    rest, frames = source
    first = texture(rest)
    rows = [register(rest, im, xy[0], first) for im in frames]
    pts = np.array([r["xy"] for r in rows])
    valid = np.array([r["valid"] for r in rows])
    confidence = np.array([r["confidence"] for r in rows])
    use = valid.sum(1) >= 7
    support = float(valid.mean())
    if use.sum() < 4:
        return dict(missing("sin correspondencia suficiente"), support=support)
    shift = pts[:, 0] - xy[0]
    delta = norm(pts[:, 0] - xy[SLOTS])
    drift = float(np.quantile(delta[use], 0.90))
    motion = float(np.quantile(norm(shift[use]), 0.90))
    score = float(np.mean(confidence.mean(1) / (1 + (delta / 5) ** 2)))
    return dict(
        score=score,
        support=support,
        motion=motion,
        drift=drift,
        reason="registro parcial" if support < 0.8 else "registro disponible",
    )

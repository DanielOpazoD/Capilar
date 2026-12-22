"""Estimar en ambos sentidos una transformación de la falange con puntos del contorno y pliegues."""

import cv2 as cv
import numpy as np

from tejido312 import associate, atlas, previous, reference_points


def windows(path):
    # El selector de contacto no ve fotogramas después de la retirada.
    from reposo69 import decode, segment
    from textura71 import windows as average

    t, x = decode(path)
    seg = segment(t, x)
    if isinstance(seg, str):
        return None
    hold = x[(t >= seg["start"] - 0.65) & (t <= seg["start"] - 0.33)]
    if not len(hold):
        return None
    press = cv.resize(
        np.median(hold, axis=0).astype("f"), (144, 256), interpolation=cv.INTER_LINEAR
    )
    return average(path, seg), press, seg["start"]


def transform(x, y, w):
    # Ajuste robusto de rotación, escala y traslación. Cada iteración reduce puntos atípicos.
    base = w.copy()
    for _ in range(4):
        if w.sum() < 4:
            return None
        mx = w @ x / w.sum()
        my = w @ y / w.sum()
        u = x - mx
        v = y - my
        denom = (w * (u * u).sum(1)).sum()
        if denom < 80:
            return None
        a = (w * (u * v).sum(1)).sum() / denom
        b = (w * (u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0])).sum() / denom
        mat = np.array([[a, b], [-b, a]])
        err = np.linalg.norm(u @ mat - v, axis=1)
        w = base / (1 + (err / 2) ** 2)
    if not (0.84 <= np.hypot(a, b) <= 1.17 and abs(b) < 0.34):
        return None
    return mat, my - mx @ mat, float(w.sum())


def transport(src, dst, points, init):
    options = {
        "winSize": (17, 17),
        "maxLevel": 2,
        "criteria": (cv.TERM_CRITERIA_COUNT | cv.TERM_CRITERIA_EPS, 15, 0.03),
        "flags": cv.OPTFLOW_USE_INITIAL_FLOW,
    }
    y, k, e = cv.calcOpticalFlowPyrLK(src, dst, points, init.copy(), **options)
    x, l, _ = cv.calcOpticalFlowPyrLK(dst, src, y, points.copy(), **options)
    distance = np.linalg.norm(x - points, axis=1)
    valid = (
        (k[:, 0] == 1)
        & (l[:, 0] == 1)
        & (distance < 3)
        & (np.linalg.norm(y - init, axis=1) < 13)
    )
    valid &= (
        (points[:, 0] > 3)
        & (points[:, 0] < 140)
        & (y[:, 0] > 3)
        & (y[:, 0] < 140)
        & (y[:, 1] < 251)
    )
    if valid.sum() < 9:
        return None
    weights = 1 / (1 + (distance[valid] / 1.3) ** 2 + (e[valid, 0] / 25.0) ** 2)
    return transform(points[valid], y[valid], weights)


def align(frames, pre, post, end):
    from textura71 import relief

    texture = [relief(frame) for frame in frames]
    src = reference_points(pre)
    target = reference_points(post)
    tail = reference_points(end)
    # Dos plantillas independientes. Un cierre bueno por sí solo no prueba identidad.
    mapped = transport(texture[0], texture[-1], src, tail)
    back = transport(texture[-1], texture[0], tail, src)
    connect = transport(texture[0], texture[1], src, target)
    if mapped is None or back is None or connect is None:
        return None
    base = atlas(pre)
    last = base @ mapped[0] + mapped[1]
    return_error = np.linalg.norm(last @ back[0] + back[1] - base, axis=1)
    post_error = np.linalg.norm(base[0] @ connect[0] + connect[1] - post.center)

    def sweep(indices, start, points, grid, initial):
        yy = initial.copy()
        out = {}
        for t in indices:
            tr = transport(texture[start], texture[t], points, yy)
            if tr is None:
                continue
            a, d, size = tr
            yy = (points @ a + d).astype("f")
            out[t] = (grid @ a + d, size)
        return out

    forward = sweep(range(1, 39), 0, src, base, target)
    reverse = sweep(range(38, 0, -1), 38, tail, last, tail)
    both = sorted(set(forward) & set(reverse))
    if len(both) < 32 or not {1, 36, 37, 38} <= set(both):
        return None
    valid = [i for i in range(1, 39) if i in forward or i in reverse]
    if len(valid) < 38:
        return None
    f = np.stack([base] + [(forward.get(i) or reverse[i])[0] for i in valid])
    b = np.stack([base] + [(reverse.get(i) or forward[i])[0] for i in valid])
    sep = np.linalg.norm(f[both, :127] - b[both, :127], axis=-1)
    strength = np.median([min(forward[i][1], reverse[i][1]) for i in both])
    return (
        f,
        b,
        {
            "loop": float(np.median(return_error)),
            "post": float(post_error),
            "common": len(both),
            "apart": float(np.quantile(sep, 0.9)),
            "support": float(strength),
        },
    )


def rays(frames, pre, post, end):
    match = align(frames, pre, post, end)
    if match is None:
        return None
    f, b, info = match
    mean = 0.5 * (f + b)
    if np.any(
        (mean[:, :127, 0] < 2)
        | (mean[:, :127, 0] >= 142)
        | (mean[:, :127, 1] < 2)
        | (mean[:, :127, 1] >= 254)
    ):
        return None
    # Un pequeño deslizamiento longitudinal compatible con la incertidumbre del origen.
    tangent = mean[:, 142] - mean[:, 0]
    offset = 1.6 * tangent / np.linalg.norm(tangent, axis=1, keepdims=True).clip(1)
    coords = np.stack([f, b, mean + offset[:, None], mean - offset[:, None]])
    from textura71 import patch, relief

    tpl = relief(frames[0]).astype("f")
    std = np.sqrt(
        np.maximum(0, cv.blur(tpl**2, (13, 13)) - cv.blur(tpl, (13, 13)) ** 2)
    )
    q = patch(std, f[0])
    quality = q / (4 + q)
    raw = np.empty((4, 39, 150, 4), dtype="f")
    for t, im in enumerate(frames):
        rgb = cv.GaussianBlur(im, (5, 5), 0.95)[:, :, ::-1].copy()
        raw[:, t, :, :3] = patch(rgb, coords[:, t].reshape(-1, 2)).reshape(4, 150, 3)
        raw[:, t, :, 3] = (
            quality
            if t == 0
            else quality / (1 + np.linalg.norm(f[t] - b[t], axis=1) ** 2)
        )
    info.update(
        x=float(pre.center[0]),
        y=float(pre.center[1]),
        radius=float(pre.radius),
        drift=float(
            np.quantile(np.linalg.norm(mean[1:, 0] - mean[0, 0], axis=-1), 0.9)
        ),
    )
    return raw.astype("e"), info, mean


def examine(path):
    data = windows(path)
    if data is None:
        return None, "segmento"
    frames, hold, onset = data
    pre = previous(frames[0], hold)
    if pre is None:
        return None, "contacto"
    post = associate(pre, frames[1])
    if post is None:
        return None, "salida"
    end = associate(post, frames[-1])
    if end is None:
        return None, "final"
    match = rays(frames, pre, post, end)
    if match is None:
        return None, "registro"
    raw, info, xy = match
    return (raw, dict(**info, onset=onset), xy), "ok"

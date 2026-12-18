"""Correspondencia por relieve local y bordes. Entrada de una película sin datos del generador."""

import cv2 as cv
import numpy as np
from reposo69 import END

K = 13
SCALE = np.array([3.0, 3.2], dtype="f")


def windows(path, seg):
    # Mismo intervalo de agregación en segundos con independencia de la frecuencia de captura.
    cap = cv.VideoCapture(str(path))
    try:
        first = None
        prev = -1.0
        total = np.zeros((39, 256, 144, 3), "f")
        count = np.zeros(39, int)
        while cap.isOpened():
            ok, im = cap.read()
            if not ok:
                break
            t = cap.get(cv.CAP_PROP_POS_MSEC) / 1000.0
            if first is None:
                first = t
            t -= first
            if t <= prev or not np.isfinite(t):
                raise ValueError("Reloj incompatible")
            prev = t
            rel = t - seg["start"]
            if rel > END + 1.0e-7:
                break
            if t <= seg["before"]:
                j = 0
            elif 0.46 <= rel < 9.875 - 1.0e-7:
                j = int(np.floor(4 * (rel - 0.375) + 1.0e-6)) + 1
            else:
                continue
            if im.shape[:2] != (256, 144):
                im = cv.resize(im, (144, 256), interpolation=cv.INTER_AREA)
            cv.accumulate(im, total[j])
            count[j] += 1
        if count[0] < 6 or min(count[1:]) < 1:
            raise ValueError("Ventana incompleta")
        total /= count[:, None, None, None].astype("f")
        return total
    finally:
        cap.release()


def anchors(xy):
    center = xy[:, :1]
    halo = center + 1.65 * (xy[:, 5:] - center)
    shaft = 0.5 * (xy[:, 7:8] - xy[:, 11:12])
    across = 0.5 * (xy[:, 5:6] - xy[:, 9:10])
    shifts = np.array([(u, v) for u in (2.25, 2.9, 3.55) for v in (-1.05, -0.54, 0.0, 0.54, 1.05)], "f")
    control = center + shaft * shifts[None, :, 0:1] + across * shifts[None, :, 1:2]
    return ((np.concatenate([xy, halo, control], 1) + 0.5) * SCALE - 0.5).astype("f")


def relief(x):
    # Rojo, banda de textura y líneas oscuras a escala de pliegue. Se evita alinear el verde.
    a = cv.GaussianBlur(x[:, :, 2], (5, 5), 0.85)
    low = cv.GaussianBlur(a, (15, 15), 3.0)
    groove = cv.morphologyEx(a, cv.MORPH_BLACKHAT, cv.getStructuringElement(cv.MORPH_ELLIPSE, (7, 7)))
    return np.clip(112 + 3.5 * (a - low) - 1.8 * groove + 0.13 * a, 0, 255).astype("u1")


def register(first, frame, base, prior, strength):
    opt = dict(
        winSize=(15, 15),
        maxLevel=1,
        criteria=(cv.TERM_CRITERIA_EPS | cv.TERM_CRITERIA_COUNT, 10, 0.04),
        flags=cv.OPTFLOW_USE_INITIAL_FLOW,
    )
    y, ok, err = cv.calcOpticalFlowPyrLK(first, frame, base, prior.copy(), **opt)
    back, ret, _ = cv.calcOpticalFlowPyrLK(frame, first, y, base.copy(), **opt)
    cycle = np.linalg.norm(back - base, axis=1)
    residual = y - prior
    shift = np.linalg.norm(residual, axis=1)
    inside = (y[:, 0] > 3) & (y[:, 0] < 140) & (y[:, 1] > 3) & (y[:, 1] < 252)
    good = ok[:, 0].astype(bool) & ret[:, 0].astype(bool) & inside & (cycle < 2.0) & (shift < 6.0)
    err = np.where(good, err[:, 0], 255.0)
    quality = np.where(
        good, strength / (1.0 + (cycle / 0.8) ** 2 + (err / 14.0) ** 2 + (shift / 5.0) ** 2), 0.0
    )
    # Si hay poco relieve, volver a la posición que dio el seguimiento de contornos de 67.
    corrected = prior + quality[:, None] * np.where(good[:, None], residual, 0.0)
    return corrected, quality, np.where(good, shift, 6.0)


def patch(x, coords):
    return cv.remap(
        x, coords[:, None, :].astype("f"), None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
    )[:, 0]


def extract(path, seg, p, *, diagnostic=False):
    frames = windows(path, seg)
    xy = anchors(
        np.concatenate((p["origin"][None, None] + (p["xy"][0] - p["xy"][0, 0])[None], p["xy"][14:]))
    )
    assert xy.shape == (39, 36, 2)
    tpl = relief(frames[0])
    base = xy[0]
    var = (
        cv.boxFilter(tpl.astype("f") ** 2, -1, (13, 13))
        - cv.boxFilter(tpl.astype("f"), -1, (13, 13)) ** 2
    )
    detail = np.sqrt(np.maximum(0, patch(var, base)))
    strength = detail / (detail + 4.0)

    def smooth(frame):
        return cv.GaussianBlur(frame, (9, 9), 1.8)[:, :, ::-1].copy()

    ref = patch(smooth(frames[0]), base)
    observations = []
    paths = []
    for im, prior in zip(frames[1:], xy[1:], strict=True):
        corrected, q, delta = register(tpl, relief(im), base, prior, strength)
        vals = smooth(im)
        v = patch(vals, corrected)
        plain = patch(vals, prior)
        d = v - ref
        ring = d[13:21]
        adjacent = np.concatenate([ring.mean(0, keepdims=True), ring[::2], ring])
        proximal = np.broadcast_to(np.median(d[21:36], axis=0), (13, 3))
        # Diferencias de densidad aproximada de dos cromaticidades con control independiente.
        log = 240 * np.log((v + 14) / (ref + 14))
        chrom = log[:, 1:] - log[:, :1]
        rel = chrom[:13] - np.median(chrom[21:36], 0)
        observations.append(
            np.column_stack(
                [
                    d[:13],
                    adjacent,
                    proximal,
                    (plain - ref)[:13],
                    ref[:13],
                    q[:13],
                    delta[:13],
                    strength[:13],
                    rel,
                ]
            )
        )
        if diagnostic:
            paths.append((corrected[:13] + 0.5) / SCALE - 0.5)
    out = np.array(observations, dtype="f")
    if out.shape != (38, 13, 20) or not np.isfinite(out).all():
        raise ValueError("Extracción no finita")
    return (out, np.stack(paths)) if diagnostic else out

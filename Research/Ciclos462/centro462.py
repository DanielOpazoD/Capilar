"""Reconstruir el punto de compresión en el marco de reposo con una sola película."""

import cv2 as cv
import numpy as np
import rastreo459 as old
from rastreo459 import INNER, SIZE, TIMES, SLOTS, norm


def decode(path, start):
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        clock = None
        refs = []
        frames = []
        while cap.grab():
            stamp = cap.get(cv.CAP_PROP_POS_MSEC) * 0.001
            if clock is None:
                clock = stamp
            t = stamp - clock
            ref = t <= 0.35
            if not ref and t < start + TIMES[len(frames)] - 0.015:
                continue
            ok, im = cap.retrieve()
            if not ok:
                return None
            bgr = cv.resize(im, SIZE, interpolation=cv.INTER_AREA)
            if ref:
                refs.append(bgr)
            else:
                if abs(t - start - TIMES[len(frames)]) > 0.08:
                    return None
                frames.append(bgr)
                if len(frames) == len(TIMES):
                    break
        if len(refs) < 5 or len(frames) != len(TIMES):
            return None
        return np.rint(np.mean(refs, 0)).astype("u1"), np.stack(frames)
    finally:
        cap.release()


def missing(reason, track=None):
    return dict(
        score=None,
        support=0.0,
        motion=None,
        drift=None,
        correction=None,
        scatter=None,
        anchor=None,
        reason=reason,
        track=track or old.missing(reason),
    ), None


def registration(rest, frames, xy):
    first = old.texture(rest)
    rows = [old.register(rest, im, xy[0], first) for im in frames]
    pts = np.stack([r["xy"] for r in rows])
    valid = np.stack([r["valid"] for r in rows])
    confidence = np.stack([r["confidence"] for r in rows])
    ok = valid.sum(1) >= 7
    if ok.sum() < 4:
        return missing(
            "sin correspondencia suficiente",
            dict(
                old.missing("sin correspondencia suficiente"),
                support=float(valid.mean()),
            ),
        )
    c = pts[:, 0]
    delta = norm(c - xy[SLOTS])
    support = float(valid.mean())
    track = dict(
        score=float(np.mean(confidence.mean(1) / (1 + (delta / 5) ** 2))),
        support=support,
        motion=float(np.quantile(norm(c[ok] - xy[0]), 0.90)),
        drift=float(np.quantile(delta[ok], 0.90)),
        reason="registro parcial" if support < 0.8 else "registro disponible",
    )
    affine = np.linalg.pinv(INNER) @ (pts - c[:, None])
    keep = (
        ok & valid[:, 0] & (np.linalg.det(affine) > 0.5) & (np.linalg.det(affine) < 2.0)
    )
    if keep.sum() < 4:
        return missing("geometría insuficiente", track)
    # Expresar todos los desplazamientos en el plano de reposo.
    diff = xy[SLOTS][keep] - c[keep]
    offsets = np.einsum("ni,nij->nj", diff, np.linalg.inv(affine[keep]))
    center = np.median(offsets, axis=0)
    correction = center / (1 + (norm(center) / 5) ** 2)
    anchor = xy[0] + correction
    centers = c + correction @ affine
    if not old.inside(anchor[None], 6)[0]:
        return missing("fuera de cuadro", track)
    use = keep & old.inside(centers, 6)
    if use.sum() < 4:
        return missing("sin instantes fiables", track)
    discrepancy = norm(centers - xy[SLOTS])
    scatter = float(np.median(norm(offsets - center)))
    confidence = confidence.mean(1)
    score = float(
        np.mean(use * confidence / (1 + (discrepancy / 5) ** 2))
        / (1 + (scatter / 4) ** 2)
    )
    summary = dict(
        score=score,
        support=float(use.mean()),
        motion=float(np.quantile(norm(centers[use] - anchor), 0.9)),
        drift=float(np.quantile(discrepancy[use], 0.9)),
        correction=float(norm(correction)),
        scatter=scatter,
        anchor=anchor.tolist(),
        reason="centro retrospectivo",
        track=track,
    )
    return summary, dict(
        anchor=anchor,
        centers=centers,
        valid=use,
        confidence=confidence,
        times=TIMES.copy(),
        affine=affine,
    )


def extract(path, capture=None):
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
    summary, samples = registration(rest[..., 2], frames[..., 2], xy)
    if samples is not None:
        samples.update(rest=rest, frames=frames)
    return summary, samples


def predict(path, capture=None):
    from reposo463 import estimate

    summary, samples = extract(path, capture)
    return dict(summary, rest=estimate(samples))

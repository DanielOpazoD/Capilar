"""Color de reposo transportado mediante cuatro áreas disjuntas de la falange."""

import cv2 as cv
import numpy as np


def missing(reason):
    return dict(
        score=None,
        agreement=None,
        support=0.0,
        end=None,
        endLow=None,
        endHigh=None,
        slope=None,
        spread=None,
        strength=None,
        time=None,
        reason=reason,
        curve=[],
        witnesses=0,
        rawEnd=None,
        drift=None,
    )


def skin(bgr, ref):
    # Coincidencia cromática relativa con la piel en reposo, evitando saturación.
    d = np.log((bgr + 0.5) / (ref + 0.5))
    return (
        (bgr.min(-1) > 14)
        & (bgr.max(-1) < 247)
        & (abs(d[..., 2]) < 0.38)
        & (np.abs(d[..., :2] - d[..., 2:]).max(-1) < 0.24)
    )


def axis(rest, anchor):
    a = np.arange(64) * np.pi / 32
    rays = np.stack([np.cos(a), np.sin(a)], -1)
    offsets = rays[:, None] * np.arange(0, 73, 3)[None, :, None]
    points = anchor + offsets
    colors = cv.remap(
        cv.GaussianBlur(rest, (5, 5), 1.0), points.astype("f"), None, cv.INTER_LINEAR
    ).astype(float)
    base = colors[0, 0]
    valid = skin(colors, base) & (colors[..., 2] > colors[..., 1] * 1.03)
    lengths = np.cumprod(valid, axis=1).sum(1)
    if lengths.max() < 18:
        return None
    width = sum(np.roll(lengths, j) for j in range(-3, 4))
    return rays[np.argmax(lengths + width)], base


def zones(direction):
    # El centro y los testigos tienen celdas de 5 x 5 píxeles en el plano de reposo.
    center = [(x, y) for y in (-5, 0, 5) for x in (-5, 0, 5)]
    outer = [
        (x * sign, y + distance)
        for distance in (0, 19)
        for sign in (-1, 1)
        for x in (4, 10, 16)
        for y in (28, 34, 40)
    ]
    xy = np.array(center + outer, dtype=float)
    grid = np.array([(x, y) for y in range(-2, 3) for x in range(-2, 3)])
    frame = np.array([direction[::-1] * [1, -1], direction])
    return (xy[:, None] + grid) @ frame


def cells(rest, frames, anchor, centers, affine, grid):
    def sample(img, points):
        samples = cv.remap(img.astype("f"), points.astype("f"), None, cv.INTER_LINEAR)
        return samples.mean(1, dtype=float)

    base = sample(rest, grid + anchor)
    values = [
        sample(im, grid @ a + c)
        for im, a, c in zip(frames, affine, centers, strict=True)
    ]
    return base, np.stack(values)


def first(t, y):
    # Cruce descriptivo. Exigir corroboración en la siguiente ventana observada.
    for j in range(1, len(y) - 1):
        if (
            y[j - 1] > 0.1
            and max(y[j : j + 2]) <= 0.1
            and max(np.diff(t[j - 1 : j + 2])) <= 1
        ):
            a = (y[j - 1] - 0.1) / (y[j - 1] - y[j])
            return float(t[j - 1] + a * (t[j] - t[j - 1]))
    return None


def estimate(samples):
    if samples is None:
        return missing("sin imágenes")
    rest, frames, anchor, centers, valid, times, affine = [
        np.asarray(samples[k])
        for k in ("rest", "frames", "anchor", "centers", "valid", "times", "affine")
    ]
    if not (
        rest.shape == (256, 144, 3)
        and frames.shape == (19, 256, 144, 3)
        and anchor.shape == (2,)
        and centers.shape == (19, 2)
        and affine.shape == (19, 2, 2)
        and valid.shape == (19,)
        and valid.dtype == np.bool_
        and rest.dtype == frames.dtype == np.uint8
        and times.shape == (19,)
        and np.all(np.diff(times) > 0)
        and np.isfinite(times).all()
        and np.isfinite(centers).all()
        and np.isfinite(anchor).all()
        and np.isfinite(affine).all()
    ):
        return missing("muestreo inválido")
    ref = axis(rest, anchor)
    if ref is None:
        return missing("falange sin continuidad")
    direction, base = ref
    before, after = cells(rest, frames, anchor, centers, affine, zones(direction))
    d = 100 * np.log((after + 0.5) / (before + 0.5))
    # Escala logarítmica. El cambio de exposición neutro se cancela antes del contraste regional.
    z = 0.75 * d[..., 1] + 0.25 * d[..., 0] - d[..., 2]
    good = (
        skin(before, base)[None]
        & valid[:, None]
        & (after.min(-1) > 14)
        & (after.max(-1) < 249)
        & (abs(d[..., 2]) < 30)
    )
    good[:, 9:] &= skin(after[:, 9:], base)
    good = good.reshape(len(times), 5, 9)
    nz = good.sum(-1)
    x = np.sort(np.where(good, z.reshape(good.shape), np.inf), axis=-1)
    k = (np.maximum(nz, 1) - 1) // 2
    med = (
        np.take_along_axis(x, k[..., None], -1)
        + np.take_along_axis(x, (nz // 2)[..., None], -1)
    )[..., 0] / 2
    present = nz[:, 1:] >= 3
    use = (present.sum(1) >= 2) & (nz[:, 0] >= 5)
    if use.sum() < 10 or not use[0] or use[-3:].sum() < 2:
        return missing("referencias incompletas")
    t = times[use]
    raw = med[use, 0]
    others = np.ma.masked_array(med[use, 1:], ~present[use])
    light = np.ma.median(others, axis=1).filled(0)
    signal = raw - light
    strength = float(signal[0])
    out = missing("blanqueamiento insuficiente")
    out.update(
        strength=strength,
        support=float(use.mean()),
        witnesses=int(np.median(present[use].sum(1))),
    )
    if strength <= 2:
        return out
    relative = signal / strength
    tail = t >= times[-3]
    end = float(np.median(relative[tail]))
    # Sensibilidad del déficit tardío a la selección de un solo testigo.
    candidates = (raw[tail, None] - others[tail]) / strength
    low = float(np.median(candidates.min(axis=1).filled()))
    high = float(np.median(candidates.max(axis=1).filled()))
    late = t >= times[-5]
    slope = float(np.polyfit(t[late], relative[late], 1)[0])
    uncertainty = np.ma.median(abs(others - light[:, None]), axis=1).filled(0)
    spread = float(np.quantile(uncertainty, 0.8) / strength)
    agreement = float(1 / (1 + (spread / 0.06) ** 2))
    # El índice describe calidad de lectura, no probabilidad de cruce.
    quality = float(
        use.mean() * agreement * min(1, strength / 7) * min(1, out["witnesses"] / 3)
    )
    return dict(
        out,
        score=quality,
        agreement=agreement,
        spread=spread,
        end=end,
        endLow=low,
        endHigh=high,
        slope=slope,
        rawEnd=float(np.median(raw[tail]) / strength),
        drift=float(np.median(light[tail]) / strength),
        time=first(t, relative),
        curve=[
            float(v / strength) if ok else None
            for v, ok in zip(np.interp(times, t, signal), use, strict=True)
        ],
        reason="referencia múltiple",
    )


def predict(path, capture=None):
    from centro462 import extract

    return estimate(extract(path, capture)[1])

"""Iluminación local con referencias separadas sobre el mismo dedo seguido por 481."""

import cv2 as cv
import numpy as np
from oculto475 import _CONT, TIMES, _fit, _loss
from reposo463 import axis, cells, skin

# Sistema solidario al eje de la falange. Parche de 4 x 4 cada 4 píxeles.
CENTER = np.array(
    [
        (x, y)
        for y in range(-16, 17, 4)
        for x in range(-16, 17, 4)
        if np.hypot(x, y) <= 16
    ],
    float,
)
REF = np.array([(x, y) for y in range(22, 67, 4) for x in range(-10, 11, 4)], float)
XY = np.vstack((CENTER, REF))
N = len(CENTER)
PIX = np.array([(x, y) for y in range(4) for x in range(4)], float) - 1.5


def extract(samples):
    if not isinstance(samples, dict) or not samples:
        return
    rest, frames, anchor, centers, valid, times, affine = [
        np.asarray(samples[k])
        for k in ("rest", "frames", "anchor", "centers", "valid", "times", "affine")
    ]
    if not (
        rest.shape == (256, 144, 3)
        and frames.shape == (19, 256, 144, 3)
        and rest.dtype == frames.dtype == np.uint8
        and anchor.shape == (2,)
        and centers.shape == (19, 2)
        and valid.shape == (19,)
        and valid.dtype == np.bool_
        and affine.shape == (19, 2, 2)
        and np.array_equal(times, TIMES)
        and np.isfinite(anchor).all()
        and np.isfinite(centers).all()
        and np.isfinite(affine).all()
    ):
        return
    ref = axis(rest, anchor)
    if ref is None:
        return
    direction, base = ref
    rot = np.array([direction[::-1] * [1, -1], direction])
    grid = (XY[:, None, :] + PIX) @ rot
    before, after = cells(rest, frames, anchor, centers, affine, grid)
    # El camino desde el ancla ha de atravesar piel sin salirse del mismo dedo.
    rays = anchor + ((XY @ rot)[:, None] * np.linspace(0, 1, 34)[None, :, None])
    trace = cv.remap(
        cv.GaussianBlur(rest, (5, 5), 1.0).astype("f"),
        rays.astype("f"),
        None,
        cv.INTER_LINEAR,
    )
    connected = (skin(trace, base) & (trace[..., 2] > 1.02 * trace[..., 1])).all(1)
    d = 100 * np.log((after + 0.5) / (before + 0.5))
    good = (
        connected[None]
        & skin(before, base)[None]
        & valid[:, None]
        & (after.min(-1) > 14)
        & (after.max(-1) < 248)
        & (abs(d[..., 2]) < 30)
    )
    good[:, N:] &= skin(after[:, N:], base)
    return before, after, good


def blank(reason):
    return dict(
        time=None,
        forecast=None,
        late=None,
        score=None,
        event=None,
        uncertainty=None,
        end=None,
        observed8=None,
        decline=None,
        curve=[],
        drift=[],
        spread=None,
        coverage=0.0,
        reason=reason,
        amplitude=None,
        left=None,
        right=None,
        near=None,
        far=None,
        fit=None,
        holdout=None,
        quality=None,
        agrees=False,
        confidence=None,
        first=None,
        gain=None,
        witnesses=0,
        crossing=None,
        advanced=False,
        precision=None,
        consistency=None,
        prior=None,
    )


def mean(x, valid):
    n = valid.sum(-1)
    return np.sum(np.where(valid, x, 0.0), axis=-1) / np.maximum(1, n)


def robust(x, valid):
    # Winsorizar desviaciones aisladas dentro de un grupo de referencia.
    def med(v):
        a = np.sort(np.where(valid, v, np.inf), axis=1)
        j = valid.sum(1)
        ids = np.arange(len(v))
        return np.where(j > 0, 0.5 * (a[ids, j // 2] + a[ids, (j - 1) // 2]), 0)

    center = med(x)[:, None]
    radius = np.maximum(0.75, 2.7 * med(abs(x - center)))[:, None]
    return mean(center + np.clip(x - center, -radius, radius), valid)


def lighting(x, good, first):
    # Descartar los píxeles que blanquearon junto al centro en el primer cuadro.
    shaft = REF[:, 1] >= 30
    early = robust(x[first : first + 1], good[first : first + 1] & shaft)[0]
    valid = good & shaft & good[first] & (abs(x[first] - early) < 3.5)
    out = []
    support = []
    for region in (REF[:, 0] < 0, REF[:, 0] > 0, REF[:, 1] < 48, REF[:, 1] >= 48):
        usable = valid & region
        support.append(usable.sum(1))
        out.append(robust(x, usable))
    return np.array(out), np.array(support), valid


def values(x, ok):
    return [
        round(float(v), 7) if allowed else None
        for v, allowed in zip(x, ok, strict=True)
    ]


def estimate(before, after, good):
    out = blank("luz sin referencias independientes")
    visible = (good[:, :N].sum(1) >= 12) & (good[:, N:].sum(1) >= 20)
    if not visible[:4].any():
        return dict(out, reason="sin tejido inicial")
    first = int(visible.argmax())
    out.update(first=first)
    d = 100 * np.log((after + 0.5) / (before + 0.5))
    x = d[..., 1] - 0.75 * d[..., 2]
    refs, n, usable = lighting(x[:, N:], good[:, N:], first)
    sides = n[:2] >= 4
    depth = n[2:] >= 4
    # Dos estimaciones laterales y dos a distinta profundidad sobre la falange.
    # La cercanía prima ligeramente si ambas profundidades son utilizables.
    near, far = refs[2:]
    slope = np.clip(near - far, -1.25, 1.25)
    full = robust(x[:, N:], usable)
    drift = 0.5 * full + 0.5 * (0.75 * near + 0.25 * far)
    ok = sides.all(0) & depth.all(0)
    if not ok[first] or ok.sum() < 8:
        return out
    a = x[:, :N] - drift[:, None]
    inner = (np.linalg.norm(CENTER, axis=1) <= 8) & good[first, :N]
    if inner.sum() < 6:
        return dict(out, reason="centro no observable")
    peak = np.median(a[first, inner])
    if peak < 4:
        return dict(out, reason="sin blanqueo localizado")
    anchored = good[first, :N] & (a[first] >= max(2.0, 0.28 * peak))
    if anchored.sum() < 9:
        return dict(out, reason="huella insuficiente")
    valid = good[:, :N] & anchored
    # Aproximación local a intensidades lineales. Aplicar la transformación
    # antes de agregar parches evita que zonas de mayor amplitud se saturen.
    curvature = 0.004 + 0.006 * np.clip((peak - 14) / 20, 0.0, 1.0)

    def estimate_curve(ref):
        z = np.expm1(curvature * (x[:, :N] - ref[:, None]).clip(-35, 60))
        return np.sum(valid * z, axis=1) / np.maximum(0.01, valid @ z[first])

    obs = estimate_curve(drift)
    alternatives = np.stack([estimate_curve(z) for z in refs])
    raw = estimate_curve(np.zeros(len(obs)))
    used = ok & (valid.sum(1) >= 0.65 * anchored.sum())
    out.update(
        curve=values(obs, used),
        drift=values(drift, used),
        prior=values(raw, used),
        amplitude=float(peak),
        witnesses=int(n[:, first].min()),
        coverage=float(used.mean()),
    )
    if (
        used.sum() < 13
        or not used[-2:].all()
        or used[-4:].sum() < 3
        or used[:6].sum() < 3
    ):
        return dict(out, reason="trayectoria incompleta")
    jitter = abs(np.diff(obs, 2))[used[:-2] & used[1:-1] & used[2:]]
    if len(jitter) < 3:
        return dict(out, reason="sin secuencia para estimar ruido")
    gap = np.ptp(alternatives, axis=0)
    spread = float(np.median(gap[used & (TIMES >= 6)]))
    noise = max(0.006, 0.6 * float(np.median(jitter)), 0.45 * spread)
    if first:
        # Escala de medio segundo inferida sin inventar una observación.
        ratio = _CONT[:, :, first]
        den = np.sqrt(noise**2 + (0.03 * _CONT) ** 2)
        loss = _loss((_CONT / ratio[:, :, None] - obs) * used / den).sum(2)
        weight = np.exp(0.5 * (loss.min() - loss))
        factor = float(np.sum(weight * ratio) / weight.sum())
        obs *= factor
        alternatives *= factor
        out.update(curve=values(obs, used))
    fit = _fit(obs, used, noise)
    gain = fit["gain"]
    residual = obs / gain
    end = float(np.mean(residual[-2:]))
    split = alternatives[:, -2:].mean(1) / gain
    old = np.mean(residual[-4:-2][used[-4:-2]])
    decline = float(old - end)
    error = max(
        noise / gain,
        0.50 * float(np.ptp(split)),
        0.5 * abs(end) * (fit["gainHigh"] - fit["gainLow"]) / gain,
    )
    agrees = bool(np.all(split < 0.1))
    evidence = fit["event"]
    crossing = None
    for j in range(1, len(obs) - 1):
        if (
            used[j - 1 : j + 2].all()
            and residual[j - 1] > 0.10
            and max(residual[j : j + 2]) <= 0.10
        ):
            crossing = float(
                TIMES[j - 1]
                + 0.5 * (residual[j - 1] - 0.1) / (residual[j - 1] - residual[j])
            )
            break
    quality = float(
        used.mean() * evidence / (1 + (error / 0.025) ** 2 + (fit["fit"] / 0.03) ** 2)
    )
    prior = np.mean(alternatives[:, -4:-2][:, used[-4:-2]], 1) / gain
    advanced = bool(decline > max(0.006, 0.7 * error) and np.all(prior > split))
    out.update(
        gain=gain,
        forecast=fit["forecast"],
        late=fit["late"],
        event=evidence,
        score=0.0,
        uncertainty=error,
        end=end,
        observed8=float(residual[15]) if used[15] else None,
        decline=decline,
        spread=spread,
        left=float(split[0]),
        right=float(split[1]),
        near=float(split[2]),
        far=float(split[3]),
        agrees=agrees,
        crossing=crossing,
        advanced=advanced,
        fit=fit["fit"],
        holdout=fit["holdout"],
        quality=quality,
        confidence=float((0.1 - max(split)) / error),
        precision=float(fit["high"] - fit["low"]),
        consistency=float(np.mean(abs(slope[used]))),
    )
    if crossing is None or max(residual[-2:]) > 0.10 or not agrees:
        return dict(out, reason="sin cruce concordante")
    if end + error > 0.10 or evidence < 0.80 or fit["forecast"] > 9.5:
        return dict(out, reason="incertidumbre terminal")
    if (
        fit["fit"] > 0.04
        or fit["holdout"] > 0.05
        or (fit["forecast"] > 6 and not advanced)
    ):
        return dict(out, reason="continuidad incierta")
    # Una señal de calidad intermedia requiere doble margen respecto del ruido
    # tanto al cruzar como al descender. Sin medio segundo inicial sólo hay hipótesis.
    clear = quality >= 0.5 and decline > 2 * error and max(split) + 2 * error < 0.10
    if (quality < 0.70 and not clear) or not advanced or first:
        return dict(out, reason="contraste terminal débil")
    return dict(out, time=fit["forecast"], score=quality, reason="cruce local apoyado")


def predict(samples):
    """Aceptar la misma malla de 481, sin el resto de metadatos de la toma.

    La curva es déficit relativo a +0,5 s. Dividir por gain para llevarla al
    origen estimado. forecast presupone continuidad y no acredita un cruce.
    """
    try:
        state = extract(samples)
        if state is not None:
            return estimate(*state)
    except (ValueError, KeyError, TypeError, IndexError, cv.error):
        pass
    return blank("sin imágenes utilizables")

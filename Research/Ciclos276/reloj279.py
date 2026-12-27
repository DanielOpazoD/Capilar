"""Confrontar el tiempo propuesto con el cambio de color anterior y posterior."""

import numpy as np
from scipy.ndimage import gaussian_filter1d
from reloj260 import paired_fit, transform

AXIS = np.arange(38) * 0.25 + 0.50


def crossings(residual):
    # Buscar las dos fronteras de un cruce sostenido a ambos lados.
    curve = gaussian_filter1d(residual, 0.92, axis=1, mode="nearest")
    pairs = (curve[:, :-1] > 0.10) & (curve[:, 1:] <= 0.10)
    idx = np.arange(len(curve))

    def edge(j):
        u = curve[idx, j]
        d = u - curve[idx, j + 1]
        t = AXIS[j] + 0.25 * ((u - 0.10) / d.clip(1.0e-6)).clip(0, 1)
        return np.where(pairs.any(1), t, 10.0)

    first = edge(pairs.argmax(1))
    last = edge(36 - pairs[:, ::-1].argmax(1))
    return first, last


def local(x, t):
    u = AXIS - t[:, None]
    w = np.exp(-0.5 * (u / 0.36) ** 2)
    w /= w.sum(1, keepdims=True).clip(1.0e-15)
    return np.einsum("ni,nij->nj", w, x)


def evidence(m, prior, curve, flat, previous, net, mean, sigma, prob, risk, track):
    a = m["a"]
    t = a["t"]
    # Ninguna lectura se normaliza por su valor final.
    color = curve[:, :, 0]
    optical = 0.5 * (previous + color)
    combined = 0.5 * (mean + optical)
    start, end = crossings(combined)
    p, q = crossings(optical)
    early, late = crossings(mean)
    stable = combined[:, -6:].reshape(-1, 2, 3).mean(2).max(1)
    changes = np.stack(
        [
            color,
            flat[:, :, 0],
            previous,
            mean,
            curve[:, :, 2],
            sigma,
            prob,
            track[:, :, 0],
            track[:, :, 1],
            track[:, :, 2],
        ],
        axis=2,
    )
    center = local(changes, t)
    back = local(changes, t - 0.85)
    ahead = local(changes, t + 0.85)
    rise = back - ahead
    contrast = rise[:, [0, 2, 3]].mean(1)
    support = curve[:, -6:, 2].mean(1)
    sensitivity = np.mean(curve[:, -6:, 2] - curve[:, -6:, 1], 1)
    options = np.column_stack(
        [
            prior,
            t + m["dt"],
            a["proposed"],
            m["net"][:, 1],
            net[:, 1],
            end,
            q,
            late,
            a["post"][:, 1],
            t + m["shift"][:, 0],
        ]
    )
    gaps = (options - t[:, None]).clip(-1, 1)
    x = np.column_stack(
        [
            t,
            a["late"],
            a["width"],
            a["trust"],
            a["low"],
            a["rg"][:, 5],
            a["shift238"],
            a["tree"][:, 0],
            gaps,
            abs(gaps),
            risk,
            net[:, 3:10],
            start - end,
            p - q,
            early - late,
            sensitivity,
            contrast,
            center,
            back,
            ahead,
            rise,
            changes[:, -6:].mean(1),
            changes[:, -6:].std(1),
        ]
    )
    if not np.isfinite(x).all():
        raise ValueError("Estimación temporal no finita")
    return x, dict(
        start=start,
        end=end,
        stable=stable,
        contrast=contrast,
        support=support,
        sensitivity=sensitivity,
        neural=late,
        optical=q,
        center=center,
        track=track,
        prob=prob,
        net=net,
        mean=mean,
        risk=risk,
        sigma=sigma,
        color=color,
        combined=combined,
        prior=prior,
    )


def fit(a, x, pairs, train):
    # La población incluye errores de asignación fuera de 6–8, sin cortar
    # según la duración verdadera del caso.
    t = a["t"]
    y = a["target"]
    take = train & np.isfinite(y) & (a["late"] > 0.50) & (t > 4.5)
    strong = take & (a["avg"] > 0.65) & (a["prior"] > 0)
    known = take & a["admitted"]
    return {
        f"{j}_{k}": v
        for j, (use, penalty) in enumerate([(take, 0.7), (strong, 0.8), (known, 1.2)])
        for k, v in enumerate(paired_fit(x, y, t, use, pairs, penalty, 0.5))
    }


def predict(x, model):
    return np.column_stack(
        [transform(x, [model[f"{j}_{k}"] for k in range(3)]) for j in range(3)]
    )


def calibrate(a, x, pairs):
    out = np.zeros((len(x), 3))
    for k in np.unique(a["g"]):
        use = a["g"] == k
        out[use] = predict(x[use], fit(a, x, pairs, ~use))
    return out


def times(m, v, shifts):
    a = m["a"]
    t = a["t"]
    regional = a["proposed"]
    known = shifts[:, 2].clip(-0.16, 0.16)
    agreed = np.median(shifts, axis=1).clip(-0.20, 0.20)
    border = (v["end"] - t).clip(-0.40, 0.40)
    consensus = np.where(agreed * border > 0, agreed, 0)
    adjustments = np.column_stack(
        [
            np.zeros(len(t)),
            v["prior"] - t,
            regional - t,
            known * 0.5,
            consensus * 0.33,
            agreed * 0.25,
            0.25 * (known + consensus),
        ]
    )
    # Ajustes para cifras previas solo donde el especialista tardío está activo.
    original = (
        t[:, None] + adjustments * ((a["late"] > 0.80) & (t >= 5.75) & (t < 8))[:, None]
    )
    mixture = np.median(
        np.column_stack([v["prior"], regional, t + m["dt"], t + agreed, v["end"]]),
        axis=1,
    )
    extra = np.column_stack(
        [
            v["prior"],
            t + m["dt"],
            t + agreed,
            mixture,
            0.6 * v["prior"] + 0.4 * (t + agreed),
            0.65 * mixture + 0.35 * (t + known),
            t + 0.5 * (consensus + known),
        ]
    )
    return original.clip(0.25, 9.9), extra.clip(0.25, 9.9)

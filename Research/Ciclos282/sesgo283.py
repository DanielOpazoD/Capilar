"""Separar el error de nivel que comparten los relojes del desacuerdo entre ellos."""

import numpy as np
from reloj279 import crossings, AXIS, local
from contrafactual254 import signals
from regla250 import measures, allowed


def design(m, v, n):
    a = m["a"]
    t = a["t"]
    # Ningún observador ve el desenlace o la identidad de un video.
    absolute = n["families"][:, :, 2:].mean(2)
    fused = 0.5 * absolute + 0.25 * (v["color"] + v["mean"])
    first, last = crossings(fused)
    fstart, flast = crossings(absolute)
    clocks = np.column_stack(
        [
            v["optical"],
            v["neural"],
            v["end"],
            flast,
            v["hyp"][:, 0],
            v["hyp"][:, 3],
            n["net"][:, 1],
            v["net"][:, 1],
            a["post"][:, 1],
            a["proposed"],
        ]
    )
    gaps = (clocks - t[:, None]).clip(-1.5, 1.5)
    spread = np.ptp(gaps[:, :4], axis=1)
    # Ruido común, respuesta al cambio de supervisión y velocidad local.
    profiles = signals(a["profile"])
    variable = np.stack(
        [
            v["color"],
            v["mean"],
            absolute,
            n["families"][:, :, 0],
            n["sigma"],
            n["prob"],
            n["track"][:, :, 0],
            n["track"][:, :, 2],
            fused,
        ],
        2,
    )
    data = np.concatenate([variable, profiles], 2)
    middle = local(data, t)
    before = local(data, t - 0.85)
    after = local(data, t + 0.85)
    rate = (before - after) / 1.7
    curvature = before + after - 2 * middle
    offset = (middle[:, :4] - 0.1) / rate[:, :4].clip(0.018, 0.16)
    times = np.stack([t, v["neural"], v["optical"], flast], axis=1)
    # Si las cuatro pendientes están desplazadas en el mismo sentido, la dispersión puede ser baja.
    common = np.median(offset, 1).clip(-1, 1)
    tail = data[:, -6:].mean(1)
    support = np.column_stack(
        [
            a["width"],
            a["low"],
            a["trust"],
            a["avg"],
            a["ready"],
            a["sensitive"],
            a["oldlow"],
            a["late"],
            a["green"],
            a["stop"],
            a["prior"],
            a["oldrisk"],
            a["shift238"],
            a["optical"],
            a["rg"],
            a["tree"],
            a["cv"],
            measures(a),
            m["q"],
            m["opt"],
            m["alt"],
            m["shift"],
            m["dt"],
            v["risk"],
            n["risk"],
            n["net"][:, 3:12],
            v["net"][:, 3:12],
            v["hyp"][:, [1, 2, 4, 5]],
            v["contrast"],
            v["sensitivity"],
            v["support"],
            v["stable"],
        ]
    )
    shape = np.column_stack(
        [
            t,
            common,
            spread,
            offset.clip(-1, 1),
            last - first,
            flast - fstart,
            gaps,
            abs(gaps),
            middle,
            rate,
            curvature,
            tail,
            data[:, -6:].std(1),
            data[:, :2].mean(1),
            np.diff(data, axis=1).std(1),
            local(data, t - 2),
            local(data, t + 1.7),
        ]
    )
    x = np.column_stack([shape, support])
    assert np.isfinite(x).all()
    return dict(
        x=x,
        shape=shape,
        times=times,
        spread=spread,
        common=common,
        first=first,
        last=last,
        stable=fused[:, -6:].reshape(-1, 2, 3).mean(2).max(1),
        rise=rate[:, 8] * 1.7,
        absolute=absolute,
        fused=fused,
    )


def permitted(a):
    return allowed(a, measures(a))


def learn_bias(d, truth, use):
    """Predecir el error común de nivel en cada instante. Supervisión solo en desarrollo."""
    x = d["shape"]
    mu = x[use].mean(0)
    sd = x[use].std(0).clip(0.002)
    h = np.column_stack([((x[use] - mu) / sd).clip(-4, 4), np.ones(int(use.sum()))])
    residual = (truth[use] - d["fused"][use]).clip(-0.15, 0.15)
    # Pérdida robusta por toma. La diagonal evita amplificar canales colineales.
    coef = np.zeros((h.shape[1], 38))
    penalty = np.eye(h.shape[1]) * 0.30 * len(h)
    penalty[-1, -1] = 0.01
    for _ in range(3):
        e = residual - h @ coef
        w = 1 / np.sqrt(1 + (e[:, 20:] ** 2).mean(1) / 0.025**2)
        coef = np.linalg.solve(
            h.T @ (w[:, None] * h) + penalty, h.T @ (w[:, None] * residual)
        )
    return dict(mu=mu, sd=sd, coef=coef)


def adjust(d, model):
    h = ((d["shape"] - model["mu"]) / model["sd"]).clip(-4, 4)
    change = (h @ model["coef"][:-1] + model["coef"][-1]).clip(-0.045, 0.045)
    corrected = d["fused"] + change
    start, end = crossings(corrected)
    return np.column_stack(
        [
            start,
            end,
            corrected[:, -6:].reshape(-1, 2, 3).mean(2).max(1),
            local(change[:, :, None], d["times"][:, 0])[:, 0],
            change[:, -6:].mean(1),
        ]
    ), corrected


def monotone(corrected, sigma):
    """Reloj de contraste monótono. No permite ignorar el cruce inestable de las señales sin restringir."""
    from scipy.optimize import isotonic_regression

    if not np.isfinite(corrected).all() or not np.isfinite(sigma).all():
        raise ValueError("Trayectoria no finita")
    curves = np.stack(
        [
            isotonic_regression(row, weights=1 / (0.02**2 + sd**2), increasing=False).x
            for row, sd in zip(corrected, sigma, strict=True)
        ]
    )
    # Exceso persistente sobre 90 % en unidades de fracción por segundo.
    area = 0.25 * np.maximum(0.1 - curves, 0).sum(1)
    after = curves <= 0.1
    j = np.maximum(after.argmax(1) - 1, 0)
    k = np.arange(len(j))
    step = (curves[k, j] - 0.1) / (curves[k, j] - curves[k, j + 1]).clip(1.0e-8)
    date = AXIS[j] + 0.25 * step.clip(0, 1)
    return np.column_stack([np.where(after.any(1) & ~after[:, 0], date, 10), area])

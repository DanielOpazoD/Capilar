"""Admisión por orden espacial y corrección acotada de fechas ya aceptadas."""

import numpy as np
from evidencia108 import aligned, features, initial, update, selection, AXIS


def candidates(a, out):
    u = features(a, out)
    # Reloj cromático de cada región. Cruce intermedio del contraste tras la retirada.
    color = np.median(out[2], 1).reshape(len(a.x), 38, 13, 3)
    contrast = color[:, :, :, 1] - color[:, :, :, 0]
    ref = contrast[:, :3].mean(1)
    rel = contrast * np.sign(ref[:, None, :])
    half = rel < 0.5 * abs(ref[:, None, :])
    halfway = np.where(half.any(1), AXIS[half.argmax(1)], 10.0)
    dispersion = np.median(abs(halfway - np.median(halfway, 1)[:, None]), 1)
    clocks = out[3][:, :, -1].reshape(len(a.x), 4, 3).mean(2)
    mismatch = abs(clocks[:, 2] - clocks[:, 3])
    tail = out[7].mean(1)[:, -3:].mean(1)
    direct = u["late"]
    location = np.median(np.stack([u["peak"], u["center"], u["median"]]), 0)
    prior = a.v[:, 1]
    date = np.where(
        u["median"] < 4,
        0.45 * prior + 0.35 * direct + 0.2 * location,
        0.65 * direct + 0.35 * location,
    )
    quality = u["quality"]
    q = (
        0.65 * u["safe"]
        + 0.35 * u["support"]
        + 0.7 * u["prior"]
        + 0.75 * quality
        + 0.35 * tail
    )
    q -= (
        1.2 * u["agreement"]
        + 0.7 * mismatch
        + 0.55 * dispersion
        + 0.55 * u["stable"]
        + 1.5 * u["risk"]
    )
    band = np.digitize(date, [4, 6])
    allow = (
        (u["vote"] > -0.25)
        & (quality > -0.75)
        & (u["tail"] < 0.11)
        & (abs(date - u["previous"]) < 0.75)
        & (aligned(u["curve"], date, 0.5) > 0.4)
        & (date > 1)
        & (date < 9.5)
    )
    return date, band, q, allow


def issue(ev, old, offset, cuts, blend):
    date, band, q, ok = ev
    new = (old < 0) & ok & (q > np.array(cuts)[band])
    # Traducir la fecha al origen del lector previo. No desplazar la retirada.
    target = date - offset
    revise = (
        (old > 0)
        & (abs(target - old) < 1.35)
        & (target > 0)
        & (date < 9.5)
        & (target < 9.75)
    )
    return np.where(new, date, np.where(revise, old + blend * (target - old), old))


def learn(a, before, out, t, shifts, split):
    old, off = initial(before, a)
    ev = candidates(a, out)
    _, b, q, ok = ev
    controls = (t < 0) | (t + shifts > 9.9)
    # Usar el peor control elegible de cada estrato y un mínimo común.
    pool = (old < 0) & controls & ok
    peak = q[pool].max(initial=0.0)
    cuts = [
        float(max(2.5, peak - 1.0, q[pool & (b == j)].max(initial=0.0))) + 1.35
        for j in range(3)
    ]

    def options():
        for blend in (0.0, 0.25, 0.5, 0.75):
            for option in ([1e6] * 3, cuts):
                yield dict(cuts=option, blend=blend), issue(ev, old, off, option, blend)

    p, r = selection(old, t, options())
    r.update(initialCuts=cuts, eligible=int(ok.sum()), eligibleControls=int(pool.sum()))
    return p, r


def apply(a, before, out, p):
    old, off = initial(before, a)
    dates = issue(candidates(a, out), old, off, p["cuts"], p["blend"])
    return update(a, before, dates, "fecha espacial a los 9,9 s")

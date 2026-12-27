"""Comparación entre continuación y detención con el mismo residuo de luz."""

import numpy as np
from evidencia102 import aligned, features, initial, update, selection


def evidence(a, out):
    u = features(a, out)
    odds = out[7].mean(1)
    # ¿Las observaciones concuerdan mejor con la predicción de continuación?
    local = aligned(odds, u["median"], 0.75)
    late = odds[:, -3:].mean(1)
    risk = u["agreement"] + 0.35 * u["stable"] + 0.35 * u["dist"]
    q = u["safe"] + 0.8 * u["prior"] + u["quality"] - 1.4 * risk
    score = np.column_stack(
        [q + local + 0.5 * late, q + 0.45 * u["vote"] + local - 0.6 * u["risk"]]
    )
    ok = (
        (u["tail"] < 0.11)
        & (u["near"] > 0.30)
        & (u["safe"] > 0)
        & (u["quality"] > -0.8)
        & (u["dist"] < 0.6)
        & (u["gap"] < 0.75)
        & (local > -0.12)
        & (late > -0.15)
    )
    dates = np.column_stack(
        [u["median"], u["late"], a.v[:, 1], 0.5 * (a.v[:, 1] + u["late"])]
    )
    for i, t in enumerate(dates.T):
        dates[aligned(u["curve"], t, 0.5) < 0.3, i] = -1
    return score, dates, ok, np.digitize(u["median"], [4.0, 6.0])


def admit(ev, old, p):
    s, dates, ok, band = ev
    t = dates[:, p["clock"]]
    good = (
        (s[:, p["route"]] > np.array(p["cuts"])[band])
        & (old < 0)
        & ok
        & (t >= 1.0)
        & (t < 9.55)
    )
    return np.where(good, t, old)


def learn(a, before, out, t, shifts, split):
    old, _ = initial(before, a)
    ev = evidence(a, out)
    s, dates, ok, band = ev
    mask = ok & ((t < 0) | (t + shifts > 9.9))
    # Permitir que un control de otro intervalo eleve el umbral local.
    # Un candidato debe superar todos los controles de su estrato aun si el lector ya emitió algo.
    cuts = []
    for j in range(s.shape[1]):
        peak = s[mask, j].max(initial=0)
        cuts.append(
            [
                float(max(2.0, peak - 1.5, s[mask & (band == b), j].max(initial=0)))
                for b in range(3)
            ]
        )

    def options():
        yield dict(clock=0, route=0, cuts=[1e6] * 3), old
        for j, line in enumerate(cuts):
            for margin in [1.35, 1.0, 1.75, 2.25, 3.0, 4.0]:
                for idx in [3, 0, 1, 2]:
                    p = dict(clock=idx, route=j, cuts=[v + margin for v in line])
                    yield p, admit(ev, old, p)

    p, r = selection(old, t, options())
    r.update(
        peaks=cuts,
        controls=[int((mask & (band == i)).sum()) for i in range(3)],
        eligible=int(ok.sum()),
    )
    return p, r


def apply(a, before, out, p):
    return update(
        a,
        before,
        admit(evidence(a, out), initial(before, a)[0], p),
        "pronóstico de recuperación corroborado",
    )

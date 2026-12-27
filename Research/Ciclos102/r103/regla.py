"""Contrastar el voto temporal con la persistencia de la huella del blanqueamiento."""

import numpy as np
from evidencia102 import aligned, initial, features, choose, apply_open


def optical(out):
    c = np.median(out[2], 1)
    r = np.median(out[6], 1)
    first = c[:, :3].mean(1, keepdims=True)
    den = 0.03 + (first**2).sum(2)
    projected = (c * first).sum(2) / den
    nuisance = (r * first).sum(2) / den
    # La amplitud paralela al déficit puede contener señal o color espurio.
    jump = np.abs(nuisance[:, -2:].mean(1) - nuisance[:, -5:-3].mean(1))
    return projected[:, -3:].mean(1), jump.clip(0, 1)


def evidence(a, out):
    u = features(a, out)
    residual, jump = optical(out)
    safety = u["safe"] + 0.85 * u["prior"] + 0.7 * u["quality"] - 1.4 * u["agreement"]
    cost = 2 * u["risk"] + u["stable"] + u["dist"]
    votes = np.column_stack(
        [
            safety - cost - 1.6 * jump,
            safety + 0.55 * u["vote"] - 1.5 * cost,
            u["vote"] + u["prior"] + 0.7 * u["quality"] - cost - 0.5 * jump,
        ]
    )
    dates = u["dates"].copy()
    for j, t in enumerate(dates.T):
        available = aligned(u["curve"], t, 0.5)
        depth = aligned(u["deficit"], t, 0.25)
        dates[(available < 0.30) | (depth > 0.145), j] = -1
    ok = (
        (u["tail"] < 0.108)
        & (residual < 0.135)
        & (u["gap"] < 0.7)
        & (u["vote"] > -0.35)
        & (u["quality"] > -0.65)
        & (u["scatter"] < 0.50)
        & (u["dist"] < 0.85)
    )
    return votes, dates, ok


def learn(a, before, out, t, shifts, split):
    return choose(
        evidence(a, out),
        initial(before, a)[0],
        t,
        shifts,
        margins=(1.25, 0.8, 1.8, 2.5, 3.0, 4.0, 5.0, 7.0, 100.0),
    )


def apply(a, before, out, p):
    return apply_open(a, before, evidence(a, out), p)

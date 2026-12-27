"""Rectificación de fecha y retractación solo si hay contradicción persistente."""

import numpy as np
from evidencia102 import features, aligned, initial, update, selection, sigmoid, AXIS


def review(a, out, old):
    u = features(a, out)
    rev = sigmoid(out[7]).mean(1)
    # Exigir también déficit abierto tras la fecha propuesta, sin evidencia previa de cruce.
    blocked = (rev[:, -3:, 1].min(1) > 0.80) & (u["deficit"][:, -3:].min(1) > 0.112)
    against = (u["curve"][:, -4:].max(1) < 0.16) & (u["curve"].max(1) < 0.5)
    veto = blocked & against & (old <= 8.5)
    return u, veto


def revise(a, old, shift, u, veto, p):
    # Convertir tiempos sobre el origen del mismo lector. Retener si hay desacuerdo grande.
    proposed = np.where(old < 6, a.v[:, 1], u["late"]) - shift
    allowed = (
        (old > 0)
        & (abs(proposed - old) < p["limit"])
        & (proposed >= 1.0)
        & (proposed + shift <= 9.75)
    )
    date = np.where(allowed, old + p["weight"] * (proposed - old), old)
    return np.where(veto & p["review"] & (old > 0), -1.0, date)


def learn(a, before, out, t, shifts, split):
    old, shift = initial(before, a)
    u, veto = review(a, out, old)

    def candidates():
        for change in [True, False]:
            if change and (veto & (old > 0) & (t > 0)).any():
                continue
            for limit in [0.75, 1.25]:
                for weight in [1.0, 0.6, 0.35, 0.0]:
                    p = dict(review=change, weight=weight, limit=limit)
                    dates = revise(a, old, shift, u, veto, p)
                    if np.any((dates != old) & (dates > 0) & (t + shifts > 9.9)):
                        continue
                    yield p, dates

    p, r = selection(old, t, candidates())
    r.update(
        contradictedAllControls=int((veto & (t < 0)).sum()),
        contradictedAllPositives=int((veto & (t > 0)).sum()),
        wouldLose=int((veto & (old > 0) & (t > 0)).sum()),
        wouldRemove=int((veto & (old > 0) & (t < 0)).sum()),
    )
    return p, r


def apply(a, before, out, p):
    old, shift = initial(before, a)
    u, veto = review(a, out, old)
    dates = revise(a, old, shift, u, veto, p)
    return update(a, before, dates, "rectificación por duración")

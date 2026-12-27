import numpy as np
from reglas90 import clocks, initial, selection, update


def evidence(a, before, out):
    z, d, c, h = out
    old, offset = initial(before, a)
    optical = np.logaddexp.reduce(z[:, :, [2, 4, 5]], axis=-1) - z[:, :, 0]
    risk = optical.mean(1) - 0.4 * optical.std(1)
    mean, mode, s, w = clocks(h)
    trust = (s < 0.52) & (w < 0.94) & (d[:, :, -3:].mean((1, 2)) < 0.155) & (risk < 0)
    dates = np.stack([mean, mode, 0.5 * (mode + a.v[:, 2])], 1) - offset[:, None]
    return old, risk, dates, trust, offset


def revise(ev, cut, clock, alpha):
    old, risk, dates, trust, offset = ev
    delta = dates[:, clock] - old
    new = np.where(
        trust & (old > 0) & (abs(delta) < 1.0) & (old + offset < 9.55),
        old + alpha * delta,
        old,
    )
    return np.where(risk > cut, -1.0, new)


def learn(a, before, out, t, shifts, split):
    ev = evidence(a, before, out)
    old, risk = ev[:2]
    safe = float(max(0.0, risk[(old > 0) & (t > 0)].max()))

    def options():
        for margin in (0.7, 0.25, 2.0, 100.0):
            for strength in (0.25, 0.12, 0.4, 0.0):
                for clock in range(3):
                    p = dict(cut=safe + margin, clock=clock, alpha=strength)
                    yield p, revise(ev, **p)

    return selection(old, t, options())


def apply(a, before, out, p):
    dates = revise(evidence(a, before, out), p["cut"], p["clock"], p["alpha"])
    return update(a, before, dates, "ajuste por déficit y luz")

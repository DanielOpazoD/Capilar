import numpy as np
from reglas90 import clocks, initial, selection, update, prob


def evidence(a, before, out):
    logits, d, c, h = out
    old, offset = initial(before, a)
    mean, mode, sigma, width = clocks(h)
    # Estimate disagreement in the timing of the residual vs clean color clock.
    axis = np.arange(38) * 0.25 + 0.5
    deficit = np.median(d, axis=1)
    stamp = np.argmax(deficit < 0.1, axis=1)
    transition = np.where((deficit < 0.1).any(1), axis[stamp], 10.0)
    valid = (
        (old > 0)
        & (old + offset < 4.0)
        & (mean < 4.25)
        & (mode < 4.25)
        & (sigma < 0.56)
        & (width < 1.0)
        & (prob(logits)[:, :, 0].mean(1) > 0.48)
    )
    estimates = (
        np.stack([mode, mean, np.median([mean, transition, mode], axis=0)], 1)
        - offset[:, None]
    )
    return old, valid, estimates, transition - mode


def revise(ev, clock, alpha, margin):
    old, valid, dates, diff = ev
    delta = dates[:, clock] - old
    return np.where(
        valid & (np.abs(delta) < 1.0) & (abs(diff) < margin), old + alpha * delta, old
    )


def learn(a, before, out, t, shifts, split):
    ev = evidence(a, before, out)

    def options():
        for clock in range(3):
            for margin in (0.65, 1.25, 10.0):
                for alpha in (0.35, 0.2, 0.5, 0.0):
                    p = dict(clock=clock, alpha=alpha, margin=margin)
                    yield p, revise(ev, **p)

    return selection(ev[0], t, options())


def apply(a, before, out, p):
    dates = revise(evidence(a, before, out), p["clock"], p["alpha"], p["margin"])
    return update(a, before, dates, "corrección rápida por gradientes")

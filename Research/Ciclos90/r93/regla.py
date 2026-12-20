import numpy as np
from reglas90 import clocks, prob, initial, selection, update


def inputs(a):
    return np.concatenate([a.x, a.rgb], 2)


def evidence(a, out):
    z, d, c, h, opt = out
    # Compare matched families. Disagreement with the non-invariant family is a warning.
    vote = z[:, :, 0] - np.logaddexp.reduce(z[:, :, 1:], axis=2)
    diff = np.abs(vote[:, :3].mean(1) - vote[:, 9:].mean(1))
    confidence = vote[:, :9].mean(1) - 0.5 * vote[:, :9].std(1) - 0.35 * diff
    mean, mode, sigma, width = clocks(h[:, :9])
    prior = a.v[:, 2]
    median = np.median([mode, prior, mean, a.v[:, 3]], axis=0)
    dates = np.column_stack([median, mode, 0.55 * prior + 0.45 * median])
    tail = d[:, :9, -3:].mean(2)
    clean = prob(opt)[:, :9, 0].mean(1)
    q = a.v[:, 13].clip(-4, 4)
    ready = a.rgb[:, -3:, 2].mean(1) - a.rgb[:, -3:, 4].mean(1)
    margin = np.column_stack(
        [
            confidence + q + ready,
            confidence
            + 0.8 * q
            + 0.5 * a.v[:, 14].clip(-3, 3)
            + clean
            - 10 * tail.std(1),
            confidence + 0.8 * ready + q - abs(mode - prior),
        ]
    )
    # No policy rescue in the short-time regime.
    possible = (
        (prior >= 4)
        & (mode >= 4)
        & (mean >= 4)
        & (median < 9.5)
        & (ready > 0)
        & (tail.mean(1) < 0.115)
        & (np.abs(mode - prior) < 0.9)
        & (width < 1.2)
        & (sigma < 0.7)
        & (vote[:, :9].mean(1) > 0)
    )
    return margin, dates, possible


def revise(ev, old, route, clock, cut):
    margin, dates, ok = ev
    t = dates[:, clock]
    return np.where(
        (old < 0) & ok & (t >= 4) & (t < 9.55) & (margin[:, route] > cut), t, old
    )


def learn(a, before, out, t, shifts, split):
    old, _ = initial(before, a)
    ev = evidence(a, out)
    margin, dates, ok = ev
    # Include difficult controls even if the consensus gate itself would reject them.
    challenge = (
        ((t < 0) | (t + shifts > 9.9)) & (dates[:, 0] >= 3.75) & (a.v[:, 2] >= 3.75)
    )

    def options():
        for route in range(3):
            top = max(0.0, float(margin[challenge, route].max()))
            for extra in (0.45, 0.15, 1.0, 100.0):
                for clock in range(3):
                    p = dict(route=route, clock=clock, cut=top + extra)
                    yield p, revise(ev, old, **p)

    p, log = selection(old, t, options())
    log.update(controls=int(challenge.sum()), proposed=int(((old < 0) & ok).sum()))
    return p, log


def apply(a, before, out, p):
    old, _ = initial(before, a)
    return update(
        a,
        before,
        revise(evidence(a, out), old, p["route"], p["clock"], p["cut"]),
        "consenso ante luz y movimiento",
    )

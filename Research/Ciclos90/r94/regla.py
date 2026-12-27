import numpy as np
from reglas90 import clocks, prob, initial, selection, update


def inputs(a):
    return np.concatenate([a.x, a.rgb], axis=2)


def estimates(out):
    z, d, c, h, art, scale = out
    center, mode, dispersion, width = clocks(h)
    p = prob(h).mean(1)
    axis = np.arange(38) * 0.25 + 0.5
    median = axis[(p.cumsum(1) >= 0.5).argmax(1)]
    expected = np.median(scale, 1)
    caution = expected + 0.5 * dispersion + 0.15 * scale.std(1)
    return center, mode, median, caution, expected


def evidence(a, before, out):
    old, offset = initial(before, a)
    z, d, c, h, art, scale = out
    mean, mode, median, caution, expected = estimates(out)
    prior = a.v[:, 2]
    clocks_ = (
        np.column_stack([mean, mode, np.median([mean, mode, median, prior], axis=0)])
        - offset[:, None]
    )
    confidence = prob(z)[:, :, 0].mean(1)
    ok = (
        (old > 0)
        & (old + offset < 9.45)
        & (confidence > 0.58)
        & (d[:, :, -2:].mean((1, 2)) < 0.12)
        & (abs(mean - mode) < 0.48)
        & (abs(mean - prior) < 0.85)
    )
    return old, clocks_, ok, caution


def revise(ev, clock, limit, weight, range_end):
    old, dates, ok, unc = ev
    delta = dates[:, clock] - old
    step = np.clip(weight * delta, -0.24, 0.24)
    take = ok & (unc < limit) & (old < range_end) & (abs(delta) < 1.0)
    return np.where(take, old + step, old)


def learn(a, before, out, t, shifts, split):
    ev = evidence(a, before, out)

    def options():
        for end in (9.5, 5.5, 4.0):
            for limit in (0.4, 0.3, 0.5):
                for weight in (0.25, 0.45, 0.65, 0.0):
                    for clock in (0, 2, 1):
                        p = dict(clock=clock, limit=limit, weight=weight, range_end=end)
                        yield p, revise(ev, **p)

    p, report = selection(ev[0], t, options())
    report.update(
        candidates=int(ev[2].sum()),
        changed=int((abs(revise(ev, **p) - ev[0]) > 1.0e-6).sum()),
    )
    return p, report


def apply(a, before, out, p):
    dates = revise(
        evidence(a, before, out), p["clock"], p["limit"], p["weight"], p["range_end"]
    )
    return update(a, before, dates, "ajuste limitado por incertidumbre")

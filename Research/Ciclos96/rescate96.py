"""Admisión selectiva. Solo se añaden cifras. El primer reloj aceptado se conserva."""

import numpy as np
from reglas90 import initial, selection, update, clocks, prob


def indicators(a, out):
    z, d, c, h = out[:4]
    # Center and periphery measured at fixed positions. Project RGB onto the early direction of blanching.
    color = np.median(c, axis=1).reshape(len(d), 38, 13, 3)
    ref = color[:, :3].mean(1, keepdims=True)
    ratio = (color * ref).sum(3) / (0.012 + (ref * ref).sum(3))
    fraction = np.median(ratio, axis=2)
    residual = fraction[:, -3:].mean(1)
    periphery = ratio[:, -3:].mean(1)
    variability = periphery.std(1)
    # Agreement is measured on the continuous predictions before any threshold.
    votes = z[:, :, 0] - np.logaddexp.reduce(z[:, :, 1:], axis=2)
    by_family = votes.reshape(len(z), 4, 3).mean(2)
    center, mode, scatter, width = clocks(h)
    previous = a.v[:, 2]
    time = np.median([center, mode, previous], axis=0)
    uncertainty = d[:, :, -3:].mean(2).std(1)
    tail = d[:, :, -3:].mean((1, 2))
    agreement = abs(previous - mode)
    ready = a.rgb[:, -3:, 2].mean(1) - a.rgb[:, -3:, 4].mean(1)
    margin = votes.mean(1) - 0.45 * votes.std(1)
    q = a.v[:, 13].clip(-4, 4)
    odds = margin + 0.85 * q + 0.4 * ready
    dates = np.column_stack([time, mode, center, 0.5 * (previous + time)])
    return dict(
        odds=odds,
        low=by_family.min(1),
        q=q,
        ready=ready,
        margin=margin,
        dates=dates,
        agreement=agreement,
        scatter=scatter,
        width=width,
        residual=residual,
        variability=variability,
        uncertainty=uncertainty,
        tail=tail,
    )


def admit(old, ev, route, clock, cut):
    scores, times, eligible = ev
    t = times[:, clock]
    use = eligible & (old < 0) & (scores[:, route] > cut) & (t >= 1.0) & (t < 9.55)
    return np.where(use, t, old)


def choose(ev, old, t, shifts, gaps=(0.6, 0.3, 1.0, 1.5, 100.0)):
    scores, dates, ok = ev
    controls = ((t < 0) | (t + shifts > 9.9)) & ok
    amounts = [float(max(0.0, s[controls].max(initial=-np.inf))) for s in scores.T]

    def options():
        for j, peak in enumerate(amounts):
            for extra in gaps:
                for clock in range(dates.shape[1]):
                    p = dict(route=j, clock=clock, cut=peak + extra)
                    yield p, admit(old, ev, **p)

    p, report = selection(old, t, options())
    report.update(
        eligible=int(ok.sum()),
        controls=int(controls.sum()),
        maxima=amounts,
        opened=int(((admit(old, ev, **p) > 0) & (old < 0)).sum()),
    )
    return p, report


def decide(a, before, ev, p):
    old, _ = initial(before, a)
    dates = admit(old, ev, p["route"], p["clock"], p["cut"])
    return update(a, before, dates, "rescate por color reconstruido")

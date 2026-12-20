"""Variables temporales. El lector no recibe identidades de mano ni referencias sintéticas."""

import numpy as np
from reglas90 import clocks, initial, update, selection, prob

AXIS = np.arange(38) * 0.25 + 0.5


def sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -50, 50)))


def aligned(series, t, lag=0.25):
    # Centro de la última ventana cuyo centro no excede t+lag.
    ix = np.floor((t + lag - 0.5) * 4).astype(int).clip(0, 37)
    return series[np.arange(len(ix)), ix]


def features(a, out):
    z, d, c, date, unc, h = out[:6]
    mean = z.mean(1)
    low = z.reshape(len(z), 4, 3, 38).mean(2).min(1)
    conf = mean - 0.55 * z.std(1)
    curve = sigmoid(z).mean(1)
    center, peak, scatter, width = clocks(h)
    late = np.median(date[:, :, -1], 1)
    spread = date[:, :, -1].std(1)
    first = np.argmax(curve > 0.5, axis=1)
    first = np.where(curve.max(1) > 0.5, AXIS[first] - 0.125, 10.0)
    previous = a.v[:, 2]
    median = np.median([late, peak, center, previous, first], axis=0)
    dates = np.column_stack(
        [
            median,
            late,
            peak,
            center,
            (median + late) * 0.5,
            (peak + late) * 0.5,
            previous,
        ]
    )
    deficit = d.mean(1)
    tail = deficit[:, -2:].mean(1)
    near = aligned(curve, median)
    depth = aligned(deficit, median)
    stable = abs(late - aligned(np.median(date, 1), median, 0.50))
    gap = abs(late - peak)
    dist = abs(previous - median)
    quality = a.v[:, 14].clip(-3, 3) - a.v[:, 15]
    prior = a.v[:, 13].clip(-4, 4)
    risk = unc[:, :, -1].mean(1)
    safe = conf[:, -1]
    support = conf[:, -3:].mean(1)
    vote = low[:, -1]
    agreement = spread + gap + scatter + 0.4 * width
    drift = curve[:, -1] - near
    return {
        k: v for k, v in locals().items() if isinstance(v, np.ndarray) and v.ndim <= 2
    }


def choose(ev, old, t, shifts, *, margins=(0.65, 1.2, 2.0, 3.0, 4.0, 6.0, 100.0)):
    scores, times, ok = ev
    controls = (t < 0) | (t + shifts > 9.9)
    peaks = [float(max(0, s[controls & ok].max(initial=-np.inf))) for s in scores.T]

    def variants():
        yield dict(route=0, clock=0, cut=1e6), old
        for j, peak in enumerate(peaks):
            for margin in margins:
                for idx in range(times.shape[1]):
                    p = dict(route=j, clock=idx, cut=peak + margin)
                    dates = admit(ev, old, p)
                    if ((dates > 0) & (old < 0)).any():
                        yield p, dates

    p, res = selection(old, t, variants())
    res.update(
        eligible=int(ok.sum()),
        controls=int((controls & ok).sum()),
        peaks=peaks,
        added=int(((old < 0) & (admit(ev, old, p) > 0)).sum()),
    )
    return p, res


def admit(ev, old, p):
    scores, times, ok = ev
    t = times[:, p["clock"]]
    allow = (
        ok & (old < 0) & (scores[:, p["route"]] > p["cut"]) & (t >= 1.0) & (t <= 9.55)
    )
    return np.where(allow, t, old)


def apply_open(a, before, ev, p):
    dates = admit(ev, initial(before, a)[0], p)
    return update(a, before, dates, "cruce corroborado por prefijos")

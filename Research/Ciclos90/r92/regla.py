import numpy as np
from reglas90 import initial, clocks, selection, update


def inputs(a):
    return np.concatenate([a.x, a.rgb], 2)


def evidence(a, out):
    logits, d, c, h = out
    margins = logits[:, :, :1] - logits[:, :, 1:]
    rivalry = (margins.mean(1) - 0.55 * margins.std(1)).min(1)
    vote = logits[:, :, 0] - np.logaddexp.reduce(logits[:, :, 1:], axis=2)
    agreement = vote.reshape(len(d), 4, 3).mean(2)
    margin = vote.mean(1) - 0.5 * vote.std(1)
    mean, mode, sigma, width = clocks(h)
    prior = a.v[:, 2]
    dated = np.median([prior, mode, mean], axis=0)
    clocks_ = np.column_stack([mode, dated, 0.6 * dated + 0.4 * prior])
    q = a.v[:, 13].clip(-4, 4)
    tail = d[:, :, -3:].mean(2)
    passed = a.rgb[:, -3:, 2].mean(1) - a.rgb[:, -3:, 4].mean(1)
    score = np.column_stack(
        [
            margin + 0.6 * rivalry + 0.7 * q,
            agreement.min(1) + q + 0.5 * passed,
            margin + q + passed - 8 * (tail.mean(1) + tail.std(1)),
        ]
    )
    use = (
        (prior > 0)
        & (abs(prior - mode) < 0.85)
        & (dated > 1.0)
        & (dated < 9.45)
        & (rivalry > -0.6)
        & (passed > 0)
        & (sigma < 0.55)
        & (width < 0.95)
        & (tail.mean(1) < 0.125)
    )
    return score, clocks_, use


def revise(ev, old, route, cut, clock):
    score, dates, use = ev
    when = dates[:, clock]
    ok = (
        use
        & (old < 0)
        & (score[:, route] > np.where(dates[:, 1] < 4.0, cut[0], cut[1]))
        & (when > 1)
        & (when < 9.55)
    )
    return np.where(ok, when, old)


def learn(a, before, out, t, shifts, split):
    old, _ = initial(before, a)
    ev = evidence(a, out)
    score, _, use = ev
    controls = use & ((t < 0) | (t + shifts > 9.9))

    def options():
        for route in range(score.shape[1]):
            high = max(0.0, float(score[controls, route].max(initial=-np.inf)))
            for gap in (0.55, 0.3, 0.9, 1.5, 100.0):
                for clock in range(3):
                    for separate in (False, True):
                        cuts = []
                        for mask in (ev[1][:, 1] < 4.0, ev[1][:, 1] >= 4.0):
                            local = score[controls & mask, route]
                            level = (
                                max(high - 0.45, float(local.max()))
                                if separate and len(local) >= 8
                                else high
                            )
                            cuts.append(level + gap)
                        p = dict(route=route, cut=cuts, clock=clock)
                        yield p, revise(ev, old, **p)

    p, report = selection(old, t, options())
    report["controlCount"] = int(controls.sum())
    return p, report


def apply(a, before, out, p):
    old, _ = initial(before, a)
    dates = revise(evidence(a, out), old, p["route"], p["cut"], p["clock"])
    return update(a, before, dates, "rescate por evidencia frente a detención")

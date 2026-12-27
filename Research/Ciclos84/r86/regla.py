"""Exigir persistencia al estimar una fecha nueva y conservar el reloj ya admitido."""

import numpy as np
from motor import fixed, predict
from r84.regla import clocks


def evidence(a, outputs):
    p, t, z, d, s = outputs
    dates = (p * t).sum(2)
    chrono = np.median(dates, axis=1)
    spread = dates.std(1)
    width = np.sqrt((p * (t - dates[:, :, None]) ** 2).sum(2)).mean(1)
    nets, rule, _ = fixed(84)
    clock = clocks(predict(nets, a.x))[0][:, rule["route"]]
    baseline = a.v[:, 2]
    median = np.median(np.column_stack([clock, chrono, baseline]), axis=1)
    # Buscar un cruce de dos ventanas. El tercio más conservador debe estar de acuerdo.
    curve = np.median(d, axis=1)
    good = (d < 0.10).mean(1) >= 2 / 3
    valid = good[:, :-1] & good[:, 1:] & (curve[:, 0, None] > 0.17)
    index = valid.argmax(1) + 1
    i = np.arange(len(p))
    left = curve[i, index - 1]
    right = curve[i, index]
    cross = 0.5 + 0.25 * (
        index - 1 + np.clip((left - 0.1) / (left - right).clip(0.002), 0, 1)
    )
    consistent = valid.any(1) & (abs(cross - median) < 1.05)
    tail = curve[:, -3:].max(1)
    earlier = curve[:, 0] - tail
    support = (0.10 - tail) / (
        0.025 + s[:, :, -3:].mean((1, 2)) + d.std(1)[:, -3:].mean(1)
    )
    margin = z[:, :, 0] - np.logaddexp.reduce(z[:, :, 1:], axis=2)
    strength = margin.mean(1) - 0.45 * margin.std(1)
    gap = abs(clock - chrono) + abs(baseline - median) + abs(cross - median)
    cost = 1.25 * spread + width + 0.9 * gap
    q = 0.5 * a.v[:, 12] + 0.5 * a.v[:, 13]
    score = strength - cost
    confidence = np.column_stack(
        [
            score + 0.65 * support,
            score + 0.5 * q + 0.55 * support,
            score + 0.45 * a.v[:, 14] + 0.55 * q,
            0.5 * score + 0.6 * q + 0.6 * a.v[:, 14] + support,
            score + 0.8 * support + 0.4 * a.v[:, 7].clip(-3, 3),
        ]
    )
    estimators = np.column_stack(
        [
            median,
            0.55 * median + 0.45 * chrono,
            0.6 * clock + 0.4 * chrono,
            0.75 * median + 0.25 * cross,
            0.7 * baseline + 0.3 * median,
        ]
    )
    admissible = (
        consistent
        & (earlier > 0.14)
        & (tail < 0.118)
        & (width < 0.95)
        & (spread < 0.57)
        & (abs(chrono - clock) < 0.9)
        & (median >= 1)
        & (median <= 9.55)
    )
    return confidence, estimators, admissible


def learn(a, before, outputs, t, shifts, split):
    mask = split == 2
    conf, clocks_, ok = evidence(a.subset(mask), [v[mask] for v in outputs])
    tt = t[mask]
    true = tt + shifts[mask]
    previous = np.array([(r or {}).get("t90", -1.0) for r in before])[mask]
    bad = ((tt < 0) | (true > 9.9)) & ok

    def metrics(d):
        result = []
        for subset in [tt > 0, tt >= 6]:
            valid = subset & (d > 0)
            e = abs(d[valid] - tt[valid])
            result.append(
                dict(
                    valid=int(valid.sum()),
                    hits=int((e < 0.5).sum()),
                    mae=float(e.mean()),
                    rate=float((e < 0.5).mean()),
                )
            )
        return result

    baseline = metrics(previous)
    rules = []
    for route in range(conf.shape[1]):
        bound = float(conf[bad, route].max()) if bad.any() else 0.0
        for extra in [0.55, 1.1]:
            cut = bound + extra
            for clock in range(clocks_.shape[1]):
                value = clocks_[:, clock]
                add = (
                    ok
                    & (previous < 0)
                    & (conf[:, route] > cut)
                    & (value >= 1.0)
                    & (value <= 9.55)
                )
                assert not (add & bad).any()
                pred = np.where(add, value, previous)
                m = metrics(pred)
                passed = all(
                    s["mae"] <= b["mae"] and s["rate"] >= b["rate"]
                    for b, s in zip(baseline, m)
                )
                utility = sum(
                    (s["hits"] - b["hits"]) * 2
                    - (s["valid"] - b["valid"]) * 0.9
                    - 25 * (s["mae"] - b["mae"])
                    for b, s in zip(baseline, m)
                )
                rules.append(
                    (
                        passed,
                        float(utility),
                        extra,
                        dict(route=route, clock=clock, cut=cut),
                        m,
                    )
                )
    ok, utility, extra, p, result = max(rules, key=lambda w: w[:3])
    return p, dict(
        before=baseline,
        after=result,
        feasible=bool(ok),
        utility=utility,
        margin=extra,
        eligibleControls=int(bad.sum()),
        alternatives=len(rules),
    )


def apply(a, before, outputs, p):
    conf, dates, good = evidence(a, outputs)
    reasons = []
    events = []
    for i, old in enumerate(before):
        t = float(dates[i, p["clock"]])
        if old:
            e = old
            why = "conservada"
        elif not good[i] or not 1 <= t <= 9.55:
            e = None
            why = "rival o desacuerdo de relojes"
        elif conf[i, p["route"]] <= p["cut"]:
            e = None
            why = "margen insuficiente"
        else:
            e = dict(t90=t, onset=float(a.start[i]), at=float(a.start[i] + 9.9))
            why = "rescate espacial"
        events.append(e)
        reasons.append(why)
    return events, reasons

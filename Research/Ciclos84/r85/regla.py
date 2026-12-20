"""Rescates sobre el reloj congelado. No se modifica la fecha de ningún admitido."""

import numpy as np
from motor import fixed, predict
from r84.regla import clocks


def evidence(a, outs):
    p, t, logit = outs
    # El mejor intervalo condicional es insuficiente si predomina una hipótesis de control.
    binary = logit[:, :6, 0] - np.logaddexp.reduce(logit[:, :6, 1:], axis=2)
    margins = logit[:, 6:, :1] - logit[:, 6:, 1:]
    rivalry = margins.mean(1) - 0.45 * margins.std(1)
    strength = rivalry.min(1)
    gate = 0.50 * strength + 0.50 * (binary.mean(1) - 0.40 * binary.std(1))
    dist = (p * t).sum(2)
    med = np.median(dist, 1)
    sigma = np.sqrt(((t - dist[:, :, None]) ** 2 * p).sum(2)).mean(1)
    nets, rule, _ = fixed(84)
    dates, spread, width = clocks(predict(nets, a.x))
    clock84 = dates[:, rule["route"]]
    prior = a.v[:, 2]
    center = np.median(np.column_stack([clock84, med, prior]), axis=1)
    anchors = np.array([(v or {}).get("t90", -1) for v in a.anchor])
    pick = np.column_stack(
        [
            center,
            0.5 * (clock84 + med),
            0.6 * prior + 0.4 * clock84,
            0.75 * center + 0.25 * np.where(anchors > 0, anchors, prior),
        ]
    )
    # No exigir un número fijo de muestras posteriores.
    disagreement = np.maximum(abs(clock84 - med), abs(center - prior))
    instability = spread + dist.std(1) + 0.35 * (sigma + width) + disagreement
    q = 0.5 * a.v[:, 12] + 0.5 * a.v[:, 13]
    quality = a.v[:, 14].clip(-4, 4)
    passed = a.x[:, -3:, 2].mean(1)
    halt = a.x[:, -3:, 4].mean(1)
    ready = passed - halt
    base = gate - 1.4 * instability
    confidence = np.column_stack(
        [
            base,
            base + 0.6 * q + 0.35 * quality,
            0.6 * base + q + 0.6 * quality + ready,
            0.4 * base + 0.8 * q + quality + a.v[:, 7].clip(-3, 3),
            base + 1.7 * ready + 0.75 * quality + 0.65 * (anchors > 0),
        ]
    )
    ok = (
        (strength > -0.4)
        & (ready > 0)
        & (center >= 1)
        & (center <= 9.55)
        & (disagreement < 0.75)
        & (sigma < 0.86)
        & (width < 1.1)
        & (spread < 0.48)
    )
    return confidence, pick, ok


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
            why = "rescate multiclase"
        events.append(e)
        reasons.append(why)
    return events, reasons

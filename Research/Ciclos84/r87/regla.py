"""Decisiones a partir del riesgo acumulado y de la fecha condicional."""

import numpy as np
from motor import fixed, predict
from r84.regla import clocks


def evidence(a, out):
    logp, t, z, phase, slope = out
    mass = np.exp(logp[:, :, :38])
    prob = mass.sum(2)
    prob_no = np.exp(logp[:, :, 38])
    density = mass / prob[:, :, None].clip(1e-12)
    individual = (density * t).sum(2)
    centers = individual.reshape(len(t), 4, 3).mean(2)
    hazard = centers[:, 1::2].mean(1)
    direct = centers[:, 0::2].mean(1)
    middle = np.median(individual, 1)
    sd = individual.std(1)
    width = np.sqrt((density * (t - individual[:, :, None]) ** 2).sum(2)).mean(1)
    disagreement = np.abs(hazard - direct)
    nets, r, _ = fixed(84)
    old = clocks(predict(nets, a.x))[0][:, r["route"]]
    alt = a.v[:, 2]
    med = np.median(np.column_stack([middle, old, alt]), 1)
    times = np.column_stack(
        [
            med,
            0.55 * middle + 0.45 * old,
            0.65 * old + 0.35 * alt,
            0.70 * med + 0.30 * hazard,
        ]
    )
    margin = np.log(prob.clip(1e-8)) - np.log(prob_no.clip(1e-8))
    logit = z[:, :, 0] - np.logaddexp.reduce(z[:, :, 1:], 2)
    votes = margin.mean(1) - 0.55 * margin.std(1)
    classify = logit.mean(1) - 0.45 * logit.std(1)
    risk = prob.mean(1)
    finish = (1 / (1 + np.exp(-np.clip(phase[:, :, -2:], -15, 15)))).mean((1, 2))
    distance = abs(middle - old) + 0.5 * abs(med - alt)
    # Penalizar una inversión pasajera. La pendiente por sí sola nunca habilita una emisión.
    j = np.clip(np.rint((med - 0.5) * 4).astype(int), 3, 37)
    tail = np.take_along_axis(slope.mean(1), j[:, None] + np.arange(-3, 1), 1)
    persistence = np.maximum(-tail, 0).mean(1)
    cost = width + sd + disagreement + distance + 0.6 * persistence
    prior = 0.5 * (a.v[:, 12] + a.v[:, 13])
    support = a.v[:, 14].clip(-3, 3)
    peak = mass.mean(1).max(1)
    signals = np.column_stack(
        [
            votes + 0.3 * classify - 1.1 * cost,
            0.5 * classify + 0.5 * prior + 0.5 * votes + support - 1.2 * cost,
            0.4 * votes + 0.6 * prior + 0.7 * support + 0.6 * peak - cost,
            0.45 * (votes + classify) + finish + peak - 1.6 * cost,
        ]
    )
    eligible = (
        (risk > 0.6)
        & (finish > 0.53)
        & (med >= 1)
        & (med <= 9.55)
        & (sd < 0.45)
        & (width < 0.86)
        & (distance < 0.85)
        & (disagreement < 0.54)
    )
    return signals, times, eligible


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
    delayed = clocks_[:, 0] >= 6
    for route in range(conf.shape[1]):
        bound = float(conf[bad, route].max()) if bad.any() else 0.0
        for extra in [0.55, 1.1]:
            cuts = []
            for group in [~delayed, delayed]:
                controls = bad & group
                # Conserva un límite compartido si hay pocos controles por banda.
                local = (
                    float(conf[controls, route].max()) if controls.sum() >= 4 else bound
                )
                cuts.append(max(bound - 0.65, local) + extra)
            cut = np.where(delayed, cuts[1], cuts[0])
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
                        dict(route=route, clock=clock, cut=cuts),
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
        elif conf[i, p["route"]] <= p["cut"][int(dates[i, 0] >= 6)]:
            e = None
            why = "margen insuficiente"
        else:
            e = dict(t90=t, onset=float(a.start[i]), at=float(a.start[i] + 9.9))
            why = "rescate por riesgo acumulado"
        events.append(e)
        reasons.append(why)
    return events, reasons

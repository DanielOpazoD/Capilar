"""Revisión limitada y admisión adicional cuando coinciden varias fuerzas de consistencia."""

import numpy as np
from motor import fixed, predict
from r84.regla import clocks


def evidence(a, out):
    p, t, z, curve, sigma = out
    date = (p * t).sum(2)
    estimate = np.median(date[:, 3:], 1)
    family = date.reshape(len(a.x), 4, 3).mean(2)
    dependence = abs(family[:, 0] - family[:, 3])
    spread = date.std(1)
    width = np.sqrt((p * (t - date[:, :, None]) ** 2).sum(2)).mean(1)
    margin = z[:, :, 0] - np.logaddexp.reduce(z[:, :, 1:], axis=2)
    evidence = margin.mean(1) - 0.55 * margin.std(1)
    nets, r, _ = fixed(84)
    previous = clocks(predict(nets, a.x))[0][:, r["route"]]
    vote = np.median(np.column_stack([estimate, previous, a.v[:, 2]]), 1)
    disagreement = abs(vote - estimate) + abs(vote - previous)
    score = 0.50 * (a.v[:, 12] + a.v[:, 13])
    confidence = 0.5 * evidence + 0.5 * score + a.v[:, 14].clip(-3, 3) * 0.6
    cost = spread + dependence + width + 0.7 * disagreement
    support = (0.10 - curve.mean(1)[:, -3:].mean(1)) / (
        0.025 + sigma.mean(1)[:, -3:].mean(1)
    )
    eligible = (
        (support > 0)
        & (dependence < 0.55)
        & (evidence > 0)
        & (spread < 0.48)
        & (width < 0.85)
        & (disagreement < 0.6)
    )
    scores = np.column_stack(
        [
            confidence - cost,
            evidence + score * 0.5 - 1.6 * cost + 0.4 * support.clip(-2, 2),
            confidence
            + 0.5 * support.clip(-2, 2)
            + 0.5 * a.v[:, 7].clip(-4, 4)
            - 1.6 * cost,
        ]
    )
    times = np.column_stack(
        [vote, 0.5 * (estimate + previous), 0.65 * estimate + 0.35 * vote]
    )
    return scores, times, eligible, cost


def proposals(a, before, q, route, cut, clock, weight):
    conf, dates, ok, cost = q
    old = np.array([(e or {}).get("t90", -1) for e in before])
    offset = (
        np.array([(e or {}).get("onset", s) for e, s in zip(before, a.start)]) - a.start
    )
    time = dates[:, clock]
    delta = time - offset - old
    review = (old > 0) & (abs(delta) < 0.8) & (abs(offset) < 0.11) & (cost < 1.5)
    revised = old + review * np.clip(weight * delta * np.exp(-cost * 0.75), -0.15, 0.15)
    extra = ok & (time >= 1) & (time <= 9.55) & (conf[:, route] > cut)
    return np.where(old > 0, revised, np.where(extra, time, -1))


def learn(a, before, out, t, shifts, split):
    assert (split == 2).all()
    q = evidence(a, out)
    old = np.array([(e or {}).get("t90", -1.0) for e in before])
    bad = ((t < 0) | (t + shifts > 9.9)) & q[2]

    def metrics(v):
        groups = []
        for mask in [t > 0, t >= 6]:
            idx = mask & (v > 0)
            e = abs(v[idx] - t[idx])
            groups.append(
                dict(
                    n=len(e),
                    hits=int((e < 0.5).sum()),
                    rate=float((e < 0.5).mean()),
                    mae=float(e.mean()),
                )
            )
        return groups

    ref = metrics(old)
    options = []
    for route in range(3):
        upper = float(q[0][bad, route].max()) if bad.any() else 0.0
        for clock in range(3):
            for weight in [0.0, 0.2, 0.4]:
                for margin in [0.65, 1.4, 1e4]:
                    rule = dict(
                        route=route, cut=upper + margin, clock=clock, weight=weight
                    )
                    v = proposals(a, before, q, **rule)
                    assert not ((v > 0) & (old < 0) & bad).any()
                    stats = metrics(v)
                    passed = all(
                        z["mae"] <= b["mae"] and z["rate"] >= b["rate"]
                        for z, b in zip(stats, ref)
                    )
                    score = sum(
                        2 * (z["hits"] - b["hits"])
                        - 0.95 * (z["n"] - b["n"])
                        - 40 * (z["mae"] - b["mae"])
                        for z, b in zip(stats, ref)
                    )
                    options.append((passed, score, -weight, margin, rule, stats))
    valid, score, _, margin, rule, stats = max(options, key=lambda r: r[:4])
    return rule, dict(
        before=ref,
        after=stats,
        feasible=valid,
        score=score,
        eligibleControls=int(bad.sum()),
        margin=margin,
        alternatives=len(options),
    )


def apply(a, before, out, p):
    values = proposals(
        a,
        before,
        evidence(a, out),
        **{k: p[k] for k in ("route", "cut", "clock", "weight")},
    )
    events = []
    reasons = []
    for old, y, start in zip(before, values, a.start):
        if y <= 0:
            e = None
            why = "sin evidencia adicional"
        elif old and old["t90"] == y:
            e = old
            why = "conservada"
        elif old:
            e = dict(old, t90=float(y), at=float(max(old["at"], start + 9.9)))
            why = "revisión por pares"
        else:
            e = dict(t90=float(y), onset=float(start), at=float(start + 9.9))
            why = "rescate por pares"
        reasons.append(why)
        events.append(e)
    return events, reasons

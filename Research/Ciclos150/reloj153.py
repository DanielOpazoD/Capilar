"""Fechar tras corroborar. La rama diferencial funciona como contraste."""

import numpy as np
from reloj147 import cues
from reloj141 import integrated, subset, sigmoid, align
from motores133 import fit, apply
from desarrollo139 import summary


def features(old, h, z, o, n):
    center, mix, p, branch, x, rich = cues(old, h, z, o)
    vote = sigmoid(n["vote"])
    phases = np.column_stack([integrated(q) for q in vote.transpose(1, 0, 2)])
    estimate = []
    for j in range(4):
        adj = align(n["level"][:, j], n["hybrid"][:, j])
        estimate.append(integrated(sigmoid((0.1 - adj) / 0.018)))
    ticks = np.column_stack([phases, *estimate, old["previousDate"]])
    gap = (ticks - center[:, None]).clip(-1.5, 1.5)
    w = vote * (1 - vote) + 0.002
    w /= w.sum(2, keepdims=True)
    extra = np.column_stack(
        [
            gap,
            abs(gap),
            phases.std(1),
            (w * n["sigma"]).sum(2),
            (w * np.gradient(n["level"], 0.25, axis=2)).sum(2),
            abs(phases[:, :2] - phases[:, 2:]),
            abs(phases[:, ::2] - phases[:, 1::2]),
        ]
    )
    xx = np.column_stack([rich, extra, extra * np.tanh((center - 5) * 0.8)[:, None]])
    return center, mix, p, x, rich, xx, phases


def times(args, models):
    c, mix, p, x, rich, xx, ph = args
    lean = 0.12 * (mix - c).clip(-0.8, 0.8)
    hybrid = 0.12 * (p - c).clip(-0.8, 0.8)

    def change(a, k):
        return np.mean([apply(a, r[k]) for r in models], 0).clip(-0.65, 0.65)

    legacy = change(rich, "original")
    new = change(xx, "augmented")
    out = dict(prior=c, conventional=ph[:, :2].mean(1), differential=ph[:, 2:].mean(1))
    for gain in (0.45, 0.7, 1.0):
        for frac in (0.0, 0.5, 1.0):
            step = (1 - frac) * legacy + frac * new
            out[f"{gain}/{frac}"] = c + (0.5 * (lean + hybrid) + gain * step).clip(
                -0.65, 0.65
            )
    return {k: v.clip(0.5, 9.75) for k, v in out.items()}


def train(old, h, z, o, n, a):
    ix = np.flatnonzero(a & old["ok"])
    args = features(*[subset(v, ix) for v in (old, h, z, o, n)])
    c, _, _, _, base, full, _ = args
    t = old["t"][ix]
    y = (t - c).clip(-0.85, 0.85)
    wt = 1 + 1.8 * np.exp(-0.5 * ((t - 7) / 1.6) ** 2)
    group = old["fold"][ix]
    models = []
    table = {}
    for j in np.unique(group):
        tr = group != j
        model = dict(
            original=fit(base[tr], y[tr], wt[tr], 630.0),
            augmented=fit(full[tr], y[tr], wt[tr], 740.0),
        )
        models.append(model)
        for k, val in times([v[~tr] for v in args], [model]).items():
            table.setdefault(k, np.zeros(len(a)))[ix[~tr]] = val
    report = {k: summary(old, a, v) for k, v in table.items()}

    def utility(k):
        def score(q):
            return q["hit"] - q["valid"] * q["mae"] - 2 * q["large"]

        return sum(score(report[k][j]) for j in ["all", "slow", "recentSlow"])

    return dict(
        name=max([k for k in table if "/" in k], key=utility), models=models
    ), report


def finish(a, starts, old, h, z, o, n, clock):
    events, details = [None] * len(a), [None] * len(a)
    ix = np.flatnonzero(a)
    if len(ix):
        args = features(*[subset(v, ix) for v in (old, h, z, o, n)])
        table = times(args, clock["models"])
        for j, i in enumerate(ix):
            y = float(table[clock["name"]][j])
            events[i] = dict(t90=y, onset=float(starts[i]), at=float(starts[i]) + 9.9)
            details[i] = {k: float(t[j]) for k, t in table.items() if "/" not in k}
            details[i]["selected"] = y
    return events, details

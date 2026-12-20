"""Sólo las dos familias sin restauración pueden corroborar una apertura."""

import numpy as np
from motores133 import apply, calibrate
from confirmar153 import sensors, evidence
from desarrollo139 import summary


def inputs(n, q, f, m, risk, previous):
    peak, unc, conf = sensors(
        {k: q[k][:, ::2] for k in ["vote", "stable", "level", "sigma"]}
    )
    old, s = evidence(n, m, f)
    agreement = (conf.min(1) > 0) & (peak.max(1) <= 0.1)
    eligible = s & previous
    # Confianza, cambio reciente y desacuerdo de fuentes. Ninguna fecha
    # propuesta y ningún dato de las dos redes con restauración.
    z = q["level"][:, ::2].astype(float)
    v = q["vote"][:, ::2].astype(float)
    recent = z[:, :, -4:]
    score = np.column_stack(
        [
            old,
            peak,
            unc,
            conf,
            abs(conf[:, 0] - conf[:, 1]),
            abs(z[:, 0] - z[:, 1]).mean(1),
            recent.std(2),
            v[:, :, -1],
            z[:, :, -7:-4].mean(2) - recent.mean(2),
        ]
    )
    conservative = conf.min(1) - 0.5 * conf.std(1)
    return (
        score,
        eligible,
        agreement,
        conservative,
        unc.max(1),
        risk + 0.012 * np.maximum(-m, 0),
    )


def scores(x, model):
    design, _, _, strength, unc, review = x
    joint = apply(design, model)
    return dict(
        optical=strength - 48 * unc,
        uncertainty=strength - 32 * unc - 73 * review,
        regularized=joint - 72 * review,
        combined=joint + strength - 50 * unc - 50 * review,
    )


def decide(accepted, margin, x, policy):
    _, eligible, agree, *_ = x
    support = scores(x, policy["model"])[policy["name"]] - policy["cut"]
    add = eligible & agree & (support > 0)
    return accepted | add, np.where(add, np.maximum(margin, support), margin)


def train(x, f, accepted, d):
    y = d["ok"]
    group = d["fold"]
    _, eligible, agree, *_ = x
    extra = eligible & ~accepted

    def fit(train):
        model = calibrate(x[0], y, train & f["persistent"])
        values = scores(x, model)
        cuts = {}
        for k, v in values.items():
            iq = np.quantile(v[train & extra & y], [0.25, 0.75])
            # También entran controles sin acuerdo en ambas ramas.
            controls = train & eligible & ~y
            assert controls.sum() > 0
            cuts[k] = float(v[controls].max() + 0.20 * (iq[1] - iq[0]))
        return model, values, cuts

    model, v, cuts = fit(np.ones_like(y))
    oof = {k: accepted.copy() for k in v}
    for j in np.unique(group):
        _, held, bounds = fit(group != j)
        for k in held:
            oof[k] |= (group == j) & extra & agree & (held[k] > bounds[k])
    report = {}
    for k in v:
        sel = accepted | (extra & agree & (v[k] > cuts[k]))
        report[k] = dict(pooled=summary(d, sel), held=summary(d, oof[k]), cut=cuts[k])

    def utility(k):
        t = report[k]
        return (
            -t["held"]["all"]["fp"],
            min(
                r["all"]["valid"] + r["recentSlow"]["valid"]
                for r in [t["held"], t["pooled"]]
            ),
        )

    name = max(report, key=utility)
    return dict(name=name, model=model, cut=cuts[name]), report

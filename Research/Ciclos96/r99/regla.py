"""Estima el error sobre manos ausentes del entrenamiento de la red."""

import numpy as np
from rescate96 import indicators, initial, choose, decide


def features(a, out):
    u = indicators(a, out)
    t = u["dates"][:, 2]
    x = np.column_stack(
        [
            t,
            a.v[:, 14],
            a.v[:, 15],
            abs(t - a.v[:, 3]),
            u["scatter"],
            u["width"],
            u["agreement"],
            u["tail"],
            u["uncertainty"],
            u["residual"],
            u["variability"],
            u["q"],
            u["low"],
            u["ready"],
        ]
    )
    return x, u


def fit(x, t, y):
    # Regularized regression on absolute residuals. No simulator information in inference.
    mu = x.mean(0)
    sd = x.std(0).clip(0.01)
    X = ((x - mu) / sd).clip(-3, 3)
    target = abs(t - y).clip(0, 1.5)
    beta = np.linalg.solve(
        X.T @ X + 65 * np.eye(X.shape[1]), X.T @ (target - target.mean())
    )
    return dict(
        mu=mu.tolist(), sd=sd.tolist(), beta=beta.tolist(), bias=float(target.mean())
    )


def evidence(a, out, risk):
    x, u = features(a, out)
    expected = (
        ((x - risk["mu"]) / risk["sd"]).clip(-3, 3) @ risk["beta"] + risk["bias"]
    ).clip(0.05, 1.5)
    trust = (
        u["odds"] - 0.5 * u["width"] + 0.5 * a.v[:, 14].clip(-3, 3) - 5 * u["residual"]
    )
    scores = np.column_stack(
        [
            trust - 5 * expected,
            trust + 0.4 * u["low"] - 8 * expected,
            u["low"] + u["q"] - 6 * expected,
        ]
    )
    ok = (
        (u["ready"] > 0)
        & (u["residual"] < 0.125)
        & (u["tail"] < 0.125)
        & (u["low"] > -0.5)
        & (u["scatter"] < 0.45)
        & (u["agreement"] < 0.9)
        & (expected < np.where(x[:, 0] < 6, 0.38, 0.46))
    )
    return scores, u["dates"], ok


def learn(a, before, out, t, shifts, split):
    from campo96 import read, path

    n = sum(
        r["idx"] is not None for k in [93, 94] for r in read(path(k) / "registros.json")
    )
    mask = np.arange(len(t)) < n
    x, u = features(a, out)
    use = mask & (t > 0)
    risk = fit(x[use], u["dates"][use, 2], t[use])
    ev = evidence(a, out, risk)
    old, _ = initial(before, a)
    # 95 calibrates thresholds independently. Older controls can only raise the safety floor.
    check = ~mask | (t < 0)
    p, report = choose(
        tuple(v[check] for v in ev),
        old[check],
        t[check],
        shifts[check],
        gaps=(1.0, 0.55, 1.5, 2.0, 3.0, 4.0, 100.0),
    )
    p["risk"] = risk
    report.update(learnedOn=int(use.sum()), calibratedOn=int((~mask).sum()))
    return p, report


def apply(a, before, out, p):
    return decide(a, before, evidence(a, out, p["risk"]), p)

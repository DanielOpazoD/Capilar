"""Evaluar si la corrección de fecha aporta algo en lecturas idénticas."""

import numpy as np
from rutas210 import DEV
from reloj178 import counts


def basis(d, point):
    center = point[:, None]
    disagreement = (d["dates"] - center).clip(-0.8, 0.8)
    bucket = np.column_stack(
        [d["fast"], d["slow"], d["trust"], d["near"], d["b202"], d["b208"]]
    )
    hinges = np.clip((center - np.arange(1, 10)) / 0.75, -1, 1)
    return np.column_stack(
        [
            bucket,
            disagreement,
            abs(disagreement),
            hinges,
            point,
            (d["seq"] - point).clip(-1, 1),
        ]
    )


def fit(x, err, mask, alpha):
    if not alpha:
        return dict(alpha=0)
    v = x[mask]
    target = err[mask].clip(-0.65, 0.65)
    mu = v.mean(0)
    sd = v.std(0).clip(0.04)
    v = np.column_stack([np.ones(len(v)), ((v - mu) / sd).clip(-3, 3)])
    weight = np.ones(len(v))
    ridge = np.eye(v.shape[1]) * alpha
    ridge[0, 0] = 1
    for _ in range(6):
        coef = np.linalg.solve(
            v.T @ (v * weight[:, None]) + ridge, v.T @ (target * weight)
        )
        weight = 0.20 / np.maximum(0.20, abs(target - v @ coef))
    return dict(alpha=alpha, mu=mu.tolist(), sd=sd.tolist(), coef=coef.tolist())


def apply(x, model, point):
    if not model["alpha"]:
        return point
    v = np.column_stack(
        [np.ones(len(x)), ((x - model["mu"]) / model["sd"]).clip(-3, 3)]
    )
    return (point + (v @ model["coef"]).clip(-0.14, 0.14)).clip(0.25, 9.75)


def select(d, cv, full, t, g, gate, active):
    x = basis(d, cv)
    options = []
    # El efecto se compara con la admisión fija y se exige mejora de error sin perder aciertos.
    for alpha in (0, 100, 400, 1600, 6400):
        trial = cv.copy()
        for k in DEV:
            i = g != k
            model = fit(x, t - cv, gate & i & np.isfinite(t), alpha)
            trial[~i] = apply(x[~i], model, cv[~i])
        score = counts(t, gate, trial)
        score.update(
            alpha=alpha,
            fast=counts(t, gate & (t < 3), trial)["hit"],
            slow=counts(t, gate & (t >= 6) & (t < 8), trial)["hit"],
        )
        options.append(score)
    ref = options[0]
    eligible = [
        q
        for q in options
        if q["mae"] <= ref["mae"]
        and q["large"] <= ref["large"]
        and all(q[k] >= ref[k] for k in ["hit", "fast", "slow"])
    ]
    best = min(eligible, key=lambda q: q["mae"])
    final = fit(basis(d, full), t - full, active & np.isfinite(t), best["alpha"])
    return final, options

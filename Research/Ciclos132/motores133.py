"""Aprender la fiabilidad relativa y combinar sin tocar la admisión."""

import numpy as np


def design(x, model):
    return np.column_stack(
        [((x - model["mu"]) / model["sd"]).clip(-3, 3), np.ones(len(x))]
    )


def fit(x, y, w, penalty):
    model = dict(mu=x.mean(0).tolist(), sd=x.std(0).clip(0.015).tolist())
    v = design(x, model)
    p = np.eye(v.shape[1]) * penalty
    p[-1, -1] = 0.001
    model["beta"] = np.linalg.solve((v.T * w) @ v + p, (v.T * w) @ y).tolist()
    return model


def apply(x, model):
    return design(x, model) @ model["beta"]


def context(data):
    return np.column_stack(
        [data["signals"], data["newSignals"]]
        if "newSignals" in data
        else [data["signals"]]
    ).astype(float)


def inputs(data):
    d = data["d"].astype(float)
    full = "newD" in data
    candidates = np.column_stack([d, data["newD"]]) if full else d
    # El 85 no vota dos veces si falta. La disponibilidad entra como rasgo.
    center = np.median(candidates, axis=1)
    delta = (candidates - center[:, None]).clip(-2, 2)
    visual = np.column_stack(
        [data["context"], data["quality"], data["vote"], data["b"], data["cur"]]
    )
    curves = np.column_stack(
        [data["space"], data["newSpace"]] if full else [data["space"]]
    )
    shape = (curves[:, :7] - center[:, None]).clip(-2, 2)
    extra = data["newSignals"][:, -12:] if full else np.empty((len(d), 0))
    time = np.tanh((center - 5.0) * 0.72)
    # Sin selección discreta del motor a partir de su fecha.
    x = np.column_stack(
        [
            visual,
            delta,
            np.abs(delta),
            time,
            center,
            shape,
            extra,
            time[:, None] * visual,
            time[:, None] * delta,
            abs(delta) * time[:, None],
        ]
    )
    return candidates, x


def fit_timing(d, x, t, good):
    delta = d[good] - t[good, None]
    e = abs(delta)
    cost = 0.65 * np.minimum(e, 1.5) + 0.35 * np.clip((e - 0.38) / 0.24, 0, 1)
    # Predicción de diferencias respecto al error medio de los relojes por video.
    rel = cost - cost.mean(1, keepdims=True)
    weight = 1 + np.exp(-0.5 * ((t[good] - 7) / 1.8) ** 2)
    xx = x[good]
    y = np.column_stack([rel, (-delta).clip(-0.75, 0.75)])
    return fit(xx, y, weight, 320.0)


def mix(d, risk, scale, blend, correct):
    score, adjust = np.split(risk, 2, axis=1)
    weight = np.exp((-scale * (score - score.min(1, keepdims=True))).clip(-30, 0))
    weight /= weight.sum(1, keepdims=True)
    center = (weight * (d + correct * adjust.clip(-0.35, 0.35))).sum(1)
    result = d[:, 0] + blend * np.clip(center - d[:, 0], -0.85, 0.85)
    return result.clip(0.5, 9.75), weight


def calibrate(x, y, valid):
    # Regresión logística con penalización L2. Entrenar sólo en el histórico.
    xx = x[valid]
    model = dict(mu=xx.mean(0).tolist(), sd=xx.std(0).clip(0.01).tolist())
    v = design(xx, model)
    beta = np.zeros(v.shape[1])
    prior = np.eye(len(beta)) * 22.0
    prior[-1, -1] = 0.001
    for _ in range(10):
        p = 1 / (1 + np.exp(-(v @ beta).clip(-36, 36)))
        step = np.linalg.solve(
            (v.T * (p * (1 - p))) @ v + prior, v.T @ (p - y[valid]) + prior @ beta
        )
        beta -= step
    model["beta"] = beta.tolist()
    return model


def fit_all(data):
    t, ok, fold = data["t"], data["ok"], data["fold"]
    d, x = inputs(data)
    features = context(data)
    pred = np.zeros((len(t), 2 * d.shape[1]))
    confidence = np.zeros((len(t), 2))
    models = []
    for k in np.unique(fold):
        keep = fold != k
        target = ~keep
        m = fit_timing(d, x, t, ok & keep)
        pred[target] = apply(x[target], m)
        masks = [keep, keep & (data["vote"] > 0.55)]
        gate = [calibrate(features, ok, valid) for valid in masks]
        confidence[target] = np.column_stack([apply(features[target], q) for q in gate])
        models.append(dict(time=m, gate=gate))
    return models, d, pred, confidence

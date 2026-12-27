"""Aprender pesos para minimizar el error de la mezcla en lugar de clasificar ganadores."""

import numpy as np
from motores133 import design


def softmax(x):
    q = np.exp(x - x.max(1, keepdims=True))
    return q / q.sum(1, keepdims=True)


def learn(x, d, t, mask, stable):
    xx = x[mask]
    model = dict(mu=xx.mean(0).tolist(), sd=xx.std(0).clip(0.02).tolist())
    v = design(xx, model)
    y = t[mask]
    dates = d[mask]
    w = (0.5 + stable[mask].astype(float)) * (
        1 + 1.5 * np.exp(-0.5 * ((y - 7) / 1.5) ** 2)
    )
    w = w / w.sum()
    theta = np.zeros((v.shape[1], d.shape[1]))
    # Gradiente analítico de una pérdida Huber regularizada en el simplex.
    for j in range(90):
        p = softmax(v @ theta)
        mix = (p * dates).sum(1)
        error = (mix - y).clip(-0.32, 0.32)
        grad = v.T @ ((w * error)[:, None] * p * (dates - mix[:, None]))
        penalty = 0.10 * theta
        penalty[-1] = 0.009 * theta[-1]
        theta -= 0.38 * (grad + penalty)
    model["beta"] = theta.tolist()
    return model


def cross(data, d, x):
    from motores133 import apply

    logits = np.zeros_like(d)
    models = []
    for k in np.unique(data["fold"]):
        keep = data["fold"] != k
        model = learn(x, d, data["t"], keep & data["ok"], data["cur"])
        logits[~keep] = apply(x[~keep], model)
        models.append(model)
    return models, logits

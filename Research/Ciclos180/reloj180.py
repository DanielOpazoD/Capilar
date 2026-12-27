"""Combinación condicional de relojes con contracción hacia un prior fijo."""

import numpy as np
from datos180 import modes


def features(a, mode):
    center = a["t178"]
    dates = [center, a["when"], a["window"]]
    s = a["support"]
    opt = a["optical"]
    context = [
        s[:, 0],
        s[:, 3],
        s[:, -1],
        opt[:, 0],
        opt[:, -1],
        opt[:, -2],
        a["strict"],
        center,
    ]
    if mode >= 181:
        _, sd, median, peak, mass = modes(a["clean"])
        dates.append(median)
        context.extend([sd, mass, median - center])
    if mode >= 183:
        for key in ["simple", "dense"]:
            mu, sd, median, peak, mass = modes(a[key])
            dates.extend([median])
            context.extend([sd, mass, 1 - a[key][:, -1]])
    dif = np.clip(np.column_stack(dates) - center[:, None], -1.0, 1.0)
    return np.column_stack([*context, np.abs(dif[:, 1:])]), dif


def softmax(x):
    a = np.exp(x - x.max(1, keepdims=True))
    return a / a.sum(1, keepdims=True)


def solve(a, t, mask, mode, reg):
    x, dif = features(a, mode)
    ix = np.isfinite(t) & mask
    x, dif = x[ix], dif[ix]
    mu = x.mean(0)
    sd = x.std(0).clip(1e-4)
    x = np.column_stack([np.ones(len(x)), ((x - mu) / sd).clip(-3, 3)])
    y = t[ix] - a["t178"][ix]
    prior = np.log(np.array([0.52, 0.32, 0.08, 0.12, 0.12, 0.12][: dif.shape[1]]))
    # Objetivo suave de error absoluto. El prior limita el efecto de pocos casos.
    b = np.zeros((x.shape[1], len(prior)))
    for j in range(130):
        w = softmax(x @ b + prior)
        pred = (w * dif).sum(1)
        err = pred - y
        grad = err / np.sqrt(0.12**2 + err**2)
        grad += 0.35 * np.tanh(err)
        g = x.T @ ((grad[:, None] * w) * (dif - pred[:, None])) / len(y)
        b -= 1.4 * (g + reg * b)
    return dict(
        mode=mode,
        mu=mu.tolist(),
        sd=sd.tolist(),
        prior=prior.tolist(),
        beta=b.tolist(),
        reg=reg,
    )


def predict(a, clock):
    x, dif = features(a, clock["mode"])
    x = np.column_stack(
        [np.ones(len(x)), ((x - clock["mu"]) / clock["sd"]).clip(-3, 3)]
    )
    w = softmax(x @ clock["beta"] + clock["prior"])
    # En desacuerdos grandes, limitar suavemente la transferencia a los otros relojes.
    agreement = 1 / (1 + (np.abs(dif[:, 1]) / 0.30) ** 4)
    w *= agreement[:, None]
    w[:, 0] += 1 - agreement
    shift = (w * dif).sum(1)
    return (a["t178"] + shift.clip(-0.38, 0.38)).clip(0.5, 9.75), w

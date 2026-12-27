"""Corroboración adicional con dos estimaciones de riesgo distintas."""

import numpy as np
from datos180 import modes


def logit(p):
    p = p.clip(0.002, 0.998)
    return np.log(p / (1 - p))


def matrix(a, mode):
    p, n, f, o, early, hn, hf, ho, hm = a["support"].T
    sd, sp, u, r, df, ss, gap, sm = a["optical"].T
    features = [
        logit(n),
        logit(f),
        logit(o),
        logit(early),
        logit(p),
        ss,
        sd,
        r,
        df,
        sp,
        u,
        gap,
        sm,
        hm,
        hf,
        ho,
        hn,
        np.abs(a["when"] - a["t178"]),
        np.abs(a["window"] - a["when"]),
        a["prior"],
        a["strict"],
    ]
    if mode >= 181:
        clean = a["clean"]
        center, width, median, peak, confidence = modes(clean)
        features.extend(
            [
                logit(1 - clean[:, -1]),
                confidence,
                width,
                abs(a["when"] - median),
                abs(center - peak),
                *a["signal"].T,
            ]
        )
    if mode >= 183:
        for key in ["simple", "dense", "gpu"]:
            dist = a[key]
            center, width, median, peak, confidence = modes(dist)
            features.extend(
                [
                    logit(1 - dist[:, -1]),
                    confidence,
                    width,
                    abs(a["when"] - median),
                    abs(peak - center),
                ]
            )
        features.extend([a["disagreement"], a["familyGap"]])
    return np.column_stack(features)


def logistic(x, y, penalty):
    mu = x.mean(0)
    sd = x.std(0).clip(1e-5)
    v = np.column_stack([np.ones(len(x)), ((x - mu) / sd).clip(-3, 3)])
    b = np.zeros(v.shape[1])
    ridge = penalty * np.eye(len(b))
    ridge[0, 0] = 1e-6
    for _ in range(25):
        p = 1 / (1 + np.exp(-(v @ b).clip(-35, 35)))
        h = v.T @ (v * (p * (1 - p))[:, None]) + ridge
        step = np.linalg.solve(h, v.T @ (p - y) + ridge @ b)
        b -= step
        if np.linalg.norm(step) < 1e-7:
            break
    return dict(center=mu.tolist(), scale=sd.tolist(), coef=b.tolist())


def apply(x, model):
    a = ((x - model["center"]) / model["scale"]).clip(-3, 3)
    return np.column_stack([np.ones(len(x)), a]) @ model["coef"]


def fit(a, t, mask, dates, mode=183):
    x = matrix(a, mode)
    positive = np.isfinite(t)
    y = np.abs(t - dates) < 0.5
    i = mask & positive
    return dict(
        mode=mode,
        cross=logistic(x[mask], positive[mask], 24.0),
        accurate=logistic(x[i], y[i], 55.0),
        tail=logistic(x[i], (np.abs(t - dates) < 1)[i], 55.0),
    )


def risks(a, models):
    x = matrix(a, models["mode"])
    return [apply(x, models[k]) for k in ("cross", "accurate", "tail")]

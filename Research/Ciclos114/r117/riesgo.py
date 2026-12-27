"""Riesgo simultáneo, ausencia de cruce y corrección acotada. Entrenamiento por lote."""

import numpy as np
from evidencia108 import sigmoid
from r114.cruce import evidence
from r115.calidad import quality


def inputs(data):
    z = data["common"]
    a, b = data[110], data[111]
    v = z["v"]
    near, high, low, alert, severe = quality(z["sat"])
    d1, d2 = b["late"], b["peak"]
    date = 0.35 * v[:, 1] + 0.25 * a["late"] + 0.20 * d1 + 0.20 * d2
    candidates = np.column_stack(
        [
            v[:, :5],
            a["median"],
            a["center"],
            a["late"],
            a["peak"],
            b["center"],
            d1,
            d2,
            a["dates"],
            b["dates"],
        ]
    )
    delta = (candidates - date[:, None]).clip(-2, 2)
    early = np.clip((4 - date) * 0.65, -1, 1)
    light = z["refs"]
    distance = abs(light[:, :, :3] - light[:, :, 7:10])
    optical = np.column_stack(
        [near, high, low, distance.mean((1, 2)), distance.max((1, 2)), z["rest"]]
    )
    votes = np.column_stack(
        [
            h[j]
            for h in (a, b)
            for j in (
                "risk",
                "near",
                "agreement",
                "safe",
                "tail",
                "bound",
                "noise",
                "stable",
                "scatter",
                "spread",
            )
        ]
    )
    x = np.column_stack(
        [
            date,
            early,
            delta,
            abs(delta),
            optical,
            v[:, 7:],
            votes,
            a["score"],
            evidence(a),
            evidence(b),
            a["families"],
            b["families"],
        ]
    )
    correction = np.column_stack(
        [
            date,
            early,
            delta,
            delta * early[:, None],
            v[:, 8:12],
            v[:, 15],
            z["rest"],
            near,
            a["tail"],
            b["tail"],
            a["stable"],
            b["stable"],
        ]
    )
    return date, x, correction


def standardized(x):
    mu = x.mean(0)
    sd = x.std(0).clip(0.025)
    return {"mu": mu.tolist(), "sd": sd.tolist()}


def design(x, params):
    return np.column_stack(
        [((x - params["mu"]) / params["sd"]).clip(-3, 3), np.ones(len(x))]
    )


def fit(x, y, binary):
    p = standardized(x)
    a = design(x, p)
    beta = np.zeros(a.shape[1])
    penalty = np.diag([36.0 if binary else 105.0] * (len(beta) - 1) + [0.001])
    for _ in range(14):
        eta = a @ beta
        if binary:
            prob = sigmoid(eta)
            w = prob * (1 - prob)
            error = prob - y
        else:
            # Huber en segundos. Los errores grandes no dominan el ajuste.
            w = 0.28 / np.maximum(0.28, abs(eta - y))
            error = (eta - y) * w
        step = np.linalg.solve((a.T * w) @ a + penalty, a.T @ error + penalty @ beta)
        beta -= step
    p["beta"] = beta.tolist()
    return p


def predict(x, p):
    return design(x, p) @ p["beta"]


def train(data, t, banks, observable):
    date, x, c = inputs(data)
    d1, d2 = data[111]["late"], data[111]["peak"]
    shared = (abs(t - d1) >= 0.5) & (abs(t - d2) >= 0.5)
    folds = []
    result = np.zeros((len(t), 3))
    for k in np.unique(banks):
        test = banks == k
        train = ~test
        timing = train & observable
        fold = dict(
            control=fit(x[train], (~observable[train]).astype(float), True),
            shared=fit(x[timing], shared[timing].astype(float), True),
            bias=fit(c[timing], t[timing] - date[timing], False),
        )
        result[test] = outputs(x[test], c[test], [fold])
        folds.append(fold)
    return folds, result


def outputs(x, c, models):
    return np.mean(
        [
            np.column_stack(
                [
                    sigmoid(predict(x, m["control"])),
                    sigmoid(predict(x, m["shared"])),
                    predict(c, m["bias"]).clip(-0.5, 0.5),
                ]
            )
            for m in models
        ],
        axis=0,
    )


def propose(data, models, oof=None):
    date, x, c = inputs(data)
    risk, joint, correction = (outputs(x, c, models) if oof is None else oof).T
    a, b = data[110], data[111]
    adj = date + correction
    quality0 = a["quality"]
    # El margen de decisión considera la divergencia de ambas arquitecturas.
    q = (
        -np.log(np.maximum(risk, 1e-6))
        - 3.5 * joint
        - 0.6 * abs(a["late"] - b["late"])
        + 0.25 * quality0
        + 0.15 * a["score"]
    )
    permitted = (
        (np.minimum(evidence(a), evidence(b)) >= 0.56)
        & (joint < 0.30)
        & (adj > 0.9)
        & (adj < 9.55)
        & (quality0 > -0.85)
        & (abs(adj - a["median"]) < 0.8)
    )
    return dict(
        date=adj,
        raw=date,
        risk=risk,
        joint=joint,
        q=q,
        band=np.digitize(adj, [4, 6]),
        ok=permitted,
    )

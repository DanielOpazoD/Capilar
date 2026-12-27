"""Discriminación de la recuperación frente a una detención y riesgo de compresión."""

import json

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from observabilidad360 import HERE, B

MODEL = HERE / "Modelos361.json"
DEV = ("Examen", "Replica")
CAL = ("Control", "Transferencia")
HISTORY = ("Regresion", "Adicional")
EVENT = [
    "event",
    "score",
    "minScore",
    "supportNew",
    "error",
    "optical",
    "drift",
    "clock",
    "d6",
    "d8",
    "end",
    "delta",
    "curve",
    "actual",
    "speed",
    "bend",
    "edge",
    "central",
    "green",
    "blue",
    "coherence",
    "rank",
    "step",
    "zones",
    "rising",
    "activity",
    "noise",
    "residual",
    "lightFit",
    "floor",
    "disagreement",
    "external",
    "falange",
    "diff",
]
LONG = [
    "late8",
    "low8",
    "t",
    "clock",
    "high",
    "low",
    "forma",
    "directa",
    "fisica",
    "d6",
    "d8",
    "end",
    "speed",
    "delta",
    "rising",
    "coherence",
    "rank",
    "actual",
    "external",
    "disagreement",
    "optical",
    "drift",
    "lightFit",
    "sigma",
]
CLOCK = [
    "t",
    "clock",
    "directa",
    "fisica",
    "late8",
    "d6",
    "d8",
    "delta",
    "actual",
    "speed",
    "signal",
    "optical",
    "drift",
    "lightFit",
    "floor",
    "disagreement",
    "residual",
    "span",
    "spectral",
    "deltaTime",
]


def table(*groups):
    data = []
    q = json.loads((B / "calidad_anterior.json").read_text())
    if any(g in HISTORY for g in groups):
        q.update(json.loads((B / "calidad_historica.json").read_text()))
    for group in groups:
        assert group in DEV + CAL + HISTORY
        for r in json.loads((B / (group + ".json")).read_text()):
            v = q.get(r["key"])
            if v:
                assert v["sha"] == r["sha"]
            r["visual"] = v["x"] if v else None
            data.append(r)
    return data


def linear(mat, target, weights, penalty, logit=True):
    x, y, w = (np.asarray(a, dtype=float) for a in (mat, target, weights))
    assert x.ndim == 2 and np.isfinite(x).all() and w.min() > 0
    w = w / w.mean()
    avg = np.average(x, weights=w, axis=0)
    sd = np.sqrt(np.average((x - avg) ** 2, weights=w, axis=0)).clip(0.001)
    z = np.column_stack([np.ones(len(x)), ((x - avg) / sd).clip(-3, 3)])

    def fn(theta):
        p = z @ theta
        if logit:
            cost = np.logaddexp(0, p) - p * y
            err = expit(p) - y
        else:
            scale = np.hypot(0.65, p - y)
            cost = 0.65 * (scale - 0.65)
            err = 0.65 * (p - y) / scale
        g = z.T @ (w * err)
        g[1:] += penalty * theta[1:]
        return w @ cost + 0.5 * penalty * (theta[1:] @ theta[1:]), g

    result = minimize(
        fn,
        np.zeros(z.shape[1]),
        jac=True,
        method="L-BFGS-B",
        options={"ftol": 1e-11, "maxiter": 1000},
    )
    assert result.success, result.message
    return {
        "n": len(x),
        "mean": avg.tolist(),
        "sd": sd.tolist(),
        "theta": result.x.tolist(),
    }


def score(x, p):
    z = ((np.asarray(x) - p["mean"]) / p["sd"]).clip(-3, 3)
    return float(np.r_[1.0, z] @ p["theta"])


def vector(m, names):
    a = dict(m, spectral=m["green"] - m["blue"], deltaTime=m["clock"] - m["t"])
    return [a[k] for k in names]


def meanclock(m):
    return 0.5 * m["clock"] + 0.3 * m["t"] + 0.2 * m["directa"]


def fit(rows):
    avail = [r for r in rows if r["m"]["valid"]]
    optic = [r for r in avail if r["visual"]]
    tissue = [r for r in avail if r["case"] != "nula"]
    true = [r for r in tissue if r["T"]]
    weights = [1 + 1.5 * (r["m"]["optical"] < -1.8) for r in tissue]
    labels = [float(bool(r["T"])) for r in tissue]
    assert len({r["seed"] for r in rows}) == 60
    targets = [float(r["T"] >= 8) for r in true]
    return {
        "codec": linear(
            [r["visual"] for r in optic],
            [r["crf"] >= 25 for r in optic],
            np.ones(len(optic)),
            5,
        ),
        "event": linear([vector(r["m"], EVENT) for r in tissue], labels, weights, 28),
        "slow": linear(
            [vector(r["m"], LONG) for r in true], targets, np.ones(len(true)), 10
        ),
        "offset": linear(
            [vector(r["m"], CLOCK) for r in true],
            [r["T"] - meanclock(r["m"]) for r in true],
            np.ones(len(true)),
            45,
            False,
        ),
    }


def predict(m, v, model):
    if not m["valid"]:
        return {
            "codec": None,
            "finish": -30.0,
            "long": -30.0,
            "corrected": 0.0,
            "loss": True,
        }
    codec = float(expit(score(v, model["codec"]))) if v else None
    offset = np.clip(score(vector(m, CLOCK), model["offset"]), -0.85, 0.85)
    return {
        "codec": codec,
        "finish": score(vector(m, EVENT), model["event"]),
        "long": score(vector(m, LONG), model["slow"]),
        "corrected": float(np.clip(meanclock(m) + offset, 0.1, 9.9)),
        "loss": bool(
            codec is not None
            and codec >= 0.65
            and (m["step"] >= 0.6 or m["still"] >= 0.75 or m["speed"] < 0.35)
        ),
    }


def attach(rows, model):
    for r in rows:
        r["p"] = predict(r["m"], r["visual"], model)
    return rows


if __name__ == "__main__":
    rows = table(*DEV)
    val = table(*CAL)
    assert not ({r["seed"] for r in rows} & {r["seed"] for r in val})
    assert not ({r["sha"] for r in rows} & {r["sha"] for r in val})
    model = fit(rows)
    MODEL.write_text(json.dumps(model, indent=2, allow_nan=False) + "\n")
    print({k: v["n"] for k, v in model.items()})

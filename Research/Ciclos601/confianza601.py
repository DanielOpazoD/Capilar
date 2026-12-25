"""Dos calibradores de investigación. Las entradas de la cámara nunca incluyen al profesor."""

import json
from functools import lru_cache

import numpy as np
from decision598 import combine, criterion, evidence, measure

from datos601 import HERE, WORK

CLASSES = ("cruce", "parcial", "tardio", "optico")
INDEX = {
    "llega": 0,
    "neutra": 0,
    "contaminada": 0,
    "detenida": 1,
    "mixta": 1,
    "deriva": 1,
    "pendiente": 2,
    "sombra": 3,
    "giro": 3,
    "reflejo": 3,
    "extendida": 3,
    "copia": 3,
    "aditiva": 3,
    "rafaga": 3,
    "nula": 3,
}
FILE = HERE / "Calibracion601.json"


def targets(rows):
    y = np.array([INDEX[r["caso"]] for r in rows])
    if not np.array_equal(y == 0, [r["verdad"] is not None for r in rows]):
        raise ValueError("Clase incompatible con el tiempo de referencia")
    return y


def logit(p):
    p = np.clip(p, 1.0e-5, 1 - 1.0e-5)
    return np.log(p) - np.log1p(-p)


def passive(p, q):
    """p contiene los 16 pronósticos pasivos. q se obtiene solo del mismo video."""
    e = evidence(p, q)
    t, s, base = measure(e, criterion())
    accept = base & (s > criterion()["corte"])
    avg = p.mean(1)
    probs = np.column_stack(
        [avg[:, 0], avg[:, 1] + avg[:, 6], avg[:, 7], avg[:, 2:6].sum(1)]
    )
    feats = np.column_stack(
        [
            logit(probs),
            logit(e["prob"]),
            e["sd"],
            logit(avg[:, 11:13]),
            e["net"],
            np.minimum(2, e["err"]),
            e["forest"],
            e["drift"],
            np.arcsinh(e["margin"]),
            np.clip(e["net"] - e["fit"], -2, 2),
            np.log1p(np.clip(q["snr"], 0, 1000)),
            np.clip(q["l"], -1, 1),
            s,
            accept,
        ]
    )
    return feats, np.where(accept, t, np.nan), e["valid"], e["prob"]


def teacher(z, valid):
    """Trayectoria y salidas congeladas del lector activo 588B."""
    trajectory = z[:, :101].astype(float)
    support, accepted, t, sigma, veto = z[:, 101:].astype(float).T
    sample = trajectory[:, [0, 10, 30, 50, 70, 80, 90, 100]]
    feats = np.column_stack(
        [
            logit(sample),
            sample,
            logit(support),
            support,
            (trajectory[:, 90:].mean(1) - trajectory[:, 70:80].mean(1)),
            accepted,
            t,
            sigma,
            veto,
        ]
    )
    return feats, np.where(accepted > 0, t, np.nan), valid, support


def active_valid(light, bright):
    return (
        np.isfinite(light).all((1, 2))
        & np.isfinite(bright).all((1, 2))
        & (light[:, :, 9:] == 1).all((1, 2))
        & (light[:, :, 3:9] >= 0).all((1, 2))
        & (abs(light) <= 10).all((1, 2))
        & (abs(bright) <= 10).all((1, 2))
    )


def inputs(name, model, work=WORK):
    if model == "600":
        with np.load(work / f"{name}_fis.npz", allow_pickle=False) as f:
            q = dict(f)
        p = np.load(work / f"{name}_redes.npy", allow_pickle=False)
        return passive(combine(p, criterion()["grupo"]), q)
    if model != "588B":
        raise ValueError("Modelo desconocido")
    with np.load(
        work / (f"{name}_entrada.npz" if work == WORK else f"{name}.npz"),
        allow_pickle=False,
    ) as f:
        valid = active_valid(f["light"], f["bright"])
    return teacher(np.load(work / f"{name}_588b.npy", allow_pickle=False), valid)


def softmax(z):
    ex = np.exp(z - z.max(1, keepdims=True))
    return ex / ex.sum(1, keepdims=True)


def transform(x, c):
    if x.ndim != 2 or x.shape[1] != len(c["mean"]) or not np.isfinite(x).all():
        raise ValueError("Entrada de confianza inválida")
    return np.clip((x - np.asarray(c["mean"])) / np.asarray(c["scale"]), -6, 6)


def compute(x, c):
    z = transform(x, c) @ np.asarray(c["weights"]).T + np.asarray(c["intercept"])
    return softmax(z / c["temperature"])


@lru_cache(None)
def card():
    c = json.loads(FILE.read_text())
    if tuple(c["classes"]) != CLASSES:
        raise ValueError("Orden de clases incorrecto")
    return c


def calibrated(model, features, valid):
    c = card()["models"][model]
    out = np.full((len(features), 4), np.nan)
    if np.any(valid):
        out[valid] = compute(features[valid], c)
    return out


def training(name, model):
    if name not in ("desarrollo", "calibracion"):
        raise ValueError("Banco reservado a evaluación")
    x, _, valid, _ = inputs(name, model)
    rows = json.loads((WORK / f"{name}.json").read_text())
    y = targets(rows)
    assert len(x) == len(y)
    return x[valid], y[valid]


def learn(model):
    from sklearn.linear_model import LogisticRegression

    x, y = training("desarrollo", model)
    v, label = training("calibracion", model)
    c = {
        "mean": x.mean(0).tolist(),
        "scale": np.maximum(x.std(0), 0.001).tolist(),
        "count": len(x),
        "calibrationCount": len(v),
        "temperature": 1.0,
    }
    fit = LogisticRegression(alpha=5.0, solver="lbfgs", max_iter=2000, tol=1e-9).fit(
        transform(x, c), y
    )
    np.testing.assert_array_equal(fit.classes_, np.arange(4))
    c.update(weights=fit.coef_.tolist(), intercept=fit.intercept_.tolist())
    np.testing.assert_allclose(
        fit.predict_proba(transform(v, c)), compute(v, c), atol=1.0e-9
    )
    z = fit.decision_function(transform(v, c))
    grid = np.linspace(0.5, 2.0, 151)
    losses = [
        -np.mean(np.log(softmax(z / t)[np.arange(len(v)), label].clip(1.0e-15)))
        for t in grid
    ]
    c["temperature"] = float(grid[np.argmin(losses)])
    return c


if __name__ == "__main__":
    doc = {"classes": CLASSES, "models": {k: learn(k) for k in ["600", "588B"]}}
    FILE.write_text(json.dumps(doc, indent=2, allow_nan=False) + "\n")
    for k, c in doc["models"].items():
        print(k, c["count"], c["calibrationCount"], c["temperature"])

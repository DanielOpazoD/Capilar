"""Decisión pasiva por toma. Sin acceso a tiempos verdaderos, familia ni salidas activas."""

import json

import numpy as np

from banco596 import HERE

RULE = HERE / "Criterio598.json"
GROUPS = {
    "A": (0,),
    "B": (1,),
    "C": (2,),
    "D": (3,),
    "BD": (1, 3),
    "CD": (2, 3),
    "ABCD": (0, 1, 2, 3),
}


def criterion():
    return json.loads(RULE.read_text())


def evidence(p, q):
    # El lector aislado recibe N × (4 semillas por brazo) × 13 estimaciones.
    p = np.asarray(p, float)
    if p.ndim != 3 or p.shape[2] != 13 or not np.isfinite(p).all():
        raise ValueError("Predicciones ausentes o inválidas")
    prob = (p[:, :, 0] + p[:, :, 10]) / 2
    net = np.median(p[:, :, 8], axis=1)
    red = q["d"]
    fit = 0.7 * red + 0.3 * q["rgb_d"]
    err = np.maximum.reduce(
        [
            np.std(p[:, :, 8], 1),
            np.mean(p[:, :, 9], 1),
            abs(net - fit) * 0.5,
            q["s"],
            q["rgb_s"] * 0.6,
        ]
    )
    ok = (
        q["valid"]
        & (q["a"] > 0.18)
        & (q["snr"] > 4)
        & (q["G"] > 0)
        & (net > 0)
        & (net <= 8)
        & (fit > 0)
    )
    # El margen mide cuánto cae el residuo bajo el 10 % en los últimos 1,5 s.
    margin = np.minimum(q["m"], q["rgb_m"])
    return {
        "net": net,
        "fit": fit,
        "prob": prob.mean(1),
        "sd": prob.std(1),
        "err": err,
        "drift": q["drift"],
        "forest": q["support"],
        "margin": margin,
        "ok": ok,
        "valid": q["valid"],
        "tail": p[:, :, 11].mean(1),
        "late": p[:, :, 7].mean(1),
    }


def raw(e):
    t = e["net"]
    return np.where(e["valid"] & (e["prob"] > 0.5) & (t > 0) & (t <= 8), t, np.nan)


def measure(e, rule):
    t = e["net"] + rule["fisica"] * (e["fit"] - e["net"])
    score = (
        e["prob"]
        - 0.45 * e["sd"]
        + rule["apoyo"] * e["forest"]
        - 0.045 * e["drift"]
        - 0.25 * e["err"]
    )
    base = (
        e["ok"]
        & (e["margin"] > rule["margen"])
        & (e["err"] < rule["maximo"])
        & (t > 0)
        & (t <= 8)
    )
    return t, score, base


def decide(e, rule):
    t, s, a = measure(e, rule)
    return np.where(a & (s > rule["corte"]), t, np.nan)


def combine(p, key):
    return p[:, GROUPS[key]].reshape(len(p), -1, 13)

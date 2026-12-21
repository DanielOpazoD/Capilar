"""Comprobar el cruce en el color sin amplificar, separado del pronóstico neuronal."""

import numpy as np
from tiempo226 import basis, shift as adjust
from rutas222 import ROOT, read
from rescate217 import evidence, fit, scores
from evidencia182 import logistic, apply


def physical(x):
    skin = x[:, :, 14:66].reshape(len(x), 38, 13, 4)
    ref = x[:, :, :14].reshape(len(x), 38, 2, 7)
    center = np.median(skin[:, :, :5, :3], 2)
    rim = np.median(skin[:, :, 5:, :3], 2)
    parts = []
    for v in [
        center,
        rim,
        center - rim,
        ref[:, :, 0, :3],
        ref[:, :, 1, :3],
        center - ref[:, :, 0, :3],
        center - ref[:, :, 1, :3],
    ]:
        for z in [v[:, :, 1] - v[:, :, 0], v[:, :, 1] - v[:, :, 2]]:
            start = np.median(z[:, :4], 1)
            tail = np.median(z[:, -4:], 1)
            noise = np.median(abs(np.diff(z, 2, axis=1)), 1) / 1.65
            scale = abs(start) + 0.03 + noise
            parts.extend(
                [
                    start,
                    tail,
                    noise,
                    tail / scale,
                    (np.median(z[:, -8:-4], 1) - tail) / scale,
                    (start - tail) / (0.03 + noise),
                ]
            )
    for i in (0, 1):
        a = center[:, :, 1] - center[:, :, 0]
        b = ref[:, :, i, 1] - ref[:, :, i, 0]
        a = a - a.mean(1, keepdims=True)
        b = b - b.mean(1, keepdims=True)
        parts.extend(
            [
                (a * b).mean(1) / (0.001 + (a * a).mean(1)),
                ref[:, :, i, 6].mean(1),
                ref[:, :, i, 3:6].mean((1, 2)),
            ]
        )
    return np.column_stack(parts).astype(float)


def design(x, net, when, s, clocks, z):
    a = evidence(x, net, when, s, clocks)
    a["raw"] = physical(x)
    a["x"] = np.column_stack([a["x"], z, a["raw"]])
    a["older"] = z
    return a


def train(a, t, m):
    return dict(stack=fit(a, t, m), raw=logistic(a["raw"][m], np.isfinite(t[m]), 35.0))


def forecast(a, model):
    return np.column_stack([scores(a, model["stack"]), apply(a["raw"], model["raw"])])


def qualify(a, u, r):
    # Ningún voto sustituye la evidencia óptica sin realzar.
    return (
        (a["oldscore"][:, 0] > 1.0)
        & (a["older"][:, 0] > 1.0)
        & (a["low"] > r["low"])
        & (a["risk"] < 0.30)
        & (a["delay"] < r["delta"])
        & (u[:, 1] > r["hit"])
        & (u[:, 2] > 2.0)
        & (u[:, 3] > r["raw"])
        & (a["precision"] > 0.45)
    )


def confidence(a, u):
    # Indicadores correlacionados, sin asumir independencia.
    return 0.50 * u[:, 0] + 0.25 * a["oldscore"][:, 0] + 0.25 * a["older"][:, 0]


def decide(a, b, u, r):
    keep = (
        b
        & (u[:, 0] > r["veto"])
        & (u[:, 3] > -1.0)
        & ((confidence(a, u) > 4.0) | (u[:, 3] > -0.5))
    )
    return keep | (~b & qualify(a, u, r) & (confidence(a, u) > r["bound"]))


def timing(a, t2, r, correction):
    # Corrección limitada. Nunca sustituir la fecha por una extrapolación libre.
    initial = a["oldtime"]
    shift = (
        r["w"] * (a["when"] - initial)
        + r["prev"] * (t2 - initial)
        + r["correction"] * correction
    )
    return initial + np.clip(shift, -0.18, 0.18)


def predict(x, net, b, when, s, clocks, z, t2):
    p = read(ROOT / "Politica226.json")
    a = design(x, net, when, s, clocks, z)
    u = forecast(a, p["model"])
    correction = adjust(basis(a, s, clocks, t2), p["clock"])
    return decide(a, b, u, p["rule"]), timing(a, t2, p["rule"], correction), u

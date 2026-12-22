"""Verificación selectiva. La referencia conserva exactamente sus tiempos."""

import json
from functools import lru_cache

import numpy as np

from senal326 import ROOT

CONFIG = ROOT / "Desarrollo328.json"


def design(z, stage, mode):
    x = [
        z[k]
        for k in (
            "p",
            "floor",
            "confidence",
            "shortfall",
            "sd",
            "quality",
            "q90",
            "risk8",
            "low",
            "oldlow",
            "stop",
            "late",
            "width",
        )
    ]
    x.extend(
        [
            abs(z["t"] - z["clock"]),
            abs(z["direct"] - z["guard"]),
            abs(z["baseline"] - z["clock"]),
        ]
    )
    if stage == "time":
        x.extend([z["clock"], abs(z["clock"] - 6.9), abs(z["t"] - 6.9)])
    if mode >= 1:
        x.extend([z["lateP"], z["lateP"] - z["p"]])
    if mode >= 2:
        x.extend([z["lossP"], z["lossLate"]])
    return np.column_stack(x)


def fit(x, labels, mask):
    a = x[mask]
    y = labels[mask].astype(float)
    if len(y) < 40 or len(set(y)) != 2:
        raise ValueError("Faltan ejemplos de ambas clases")
    mu = a.mean(0)
    sd = a.std(0).clip(0.03)
    m = np.column_stack([np.ones(len(a)), ((a - mu) / sd).clip(-4, 4)])
    w = np.zeros(m.shape[1])
    ridge = np.diag([0.0] + [7.0] * (len(w) - 1))
    for _ in range(24):
        p = 1 / (1 + np.exp(-(m @ w).clip(-25, 25)))
        h = (m.T * (p * (1 - p))) @ m + ridge
        w += np.linalg.solve(h, m.T @ (y - p) - ridge @ w)
    return {
        "n": len(y),
        "pos": int(y.sum()),
        "mu": mu.tolist(),
        "sd": sd.tolist(),
        "weights": w.tolist(),
    }


def score(x, model):
    w = np.asarray(model["weights"])
    return 1 / (
        1
        + np.exp(
            -(w[0] + ((x - model["mu"]) / model["sd"]).clip(-4, 4) @ w[1:]).clip(
                -25, 25
            )
        )
    )


def candidate(z):
    # Propuesta autónoma a partir de la retícula en las ramas entrenadas con RGB.
    return z["clock"] + 0.20 * np.clip(z["t"] - z["clock"], -0.4, 0.4)


def optical(z):
    return (
        z["geom"].astype(bool)
        & z["available"].astype(bool)
        & ~z["veto"].astype(bool)
        & (z["late"] > 0.65)
        & (z["clock"] >= 5.5)
        & (z["clock"] < 7.7)
        & (z["t"] > 5.0)
        & (z["width"] < 1.0)
        & (z["stop"] < 0.30)
        & (z["oldlow"] > 0.65)
    )


def learned(z, y, use, mode):
    active = np.isfinite(y)
    right = abs(candidate(z) - y) < 0.5
    # Todos los controles quedan en el entrenamiento del verificador de existencia.
    base = use & z["geom"].astype(bool) & (z["clock"] >= 4.0)
    return {
        "mode": mode,
        "event": fit(design(z, "event", mode), active, base),
        "time": fit(design(z, "time", mode), right, base & active),
    }


def predict(z, model):
    return tuple(
        score(design(z, k, model["mode"]), model[k]) for k in ("event", "time")
    )


def admission(z, p, q, mode, level):
    # Los tres niveles más restrictivos exigen acuerdo de los dos relojes y menor incertidumbre.
    err, agreement, cut, sd, minimum = level
    witness = (z["lateP"] >= 0.82) if mode else np.ones(len(p), bool)
    stop = (
        (z["lossP"] >= 0.055) & (z["lossLate"] >= 0.02)
        if mode >= 2
        else np.ones(len(p), bool)
    )
    event = (
        (p >= cut)
        & (z["p"] >= 0.94)
        & (z["floor"] >= 0.77)
        & (z["shortfall"] < 0.093)
        & witness
    )
    clock = (
        (q >= minimum)
        & (z["q90"] < err)
        & (z["sd"] < sd)
        & (abs(z["t"] - z["clock"]) < agreement)
    )
    return event, stop, clock


def scale(z):
    return np.clip(z["q90"], 0.30, 1.25)


def selection(z, p, q, mode, level):
    e, s, c = admission(z, p, q, mode, level)
    t = candidate(z)
    margin = np.maximum(z["upper"], t + scale(z))
    eligible = optical(z)
    boundary = (z["risk8"] < 0.09) & (margin < 8)
    return eligible & e & s & c & boundary, np.select(
        [~eligible, ~e, ~s, ~c, ~boundary],
        ["óptica", "cruce", "detención", "tiempo", "frontera"],
        default="adicional",
    )


def decide(z, config):
    if {"T", "seed", "arm", "format", "g", "target", "key", "y"}.intersection(z):
        raise ValueError("Se recibieron metadatos de simulación")
    method = config["model"]
    p, q = predict(z, method)
    passed, why = selection(z, p, q, method["mode"], config["level"])
    old = z["admitted"].astype(bool)
    light = old & z["light"].astype(bool) & (z["t"] >= 3)
    t = np.where(old, z["t"], candidate(z))
    radius = np.where(t < 5.5, config["other"], scale(z) * config["late"])
    add = passed & ~old & (t + radius < 8) & config["allow"]
    route = np.select(
        [light, old, add, passed],
        ["luz", "previa", "adicional", "intervalo"],
        default=why,
    )
    return {
        "keep": (old & ~light) | add,
        "t": t,
        "route": route,
        "lo": np.maximum(0.0, t - radius),
        "hi": np.minimum(9.9, t + radius),
        "cross": p,
        "correct": q,
    }


@lru_cache(None)
def parameters():
    return json.loads(CONFIG.read_text())

"""Decisiones separadas de existencia, tiempo y posición respecto a ocho segundos."""

import json
from functools import lru_cache

import numpy as np
from regla328 import fit, score

from senal331 import ROOT

CONFIG = ROOT / "Desarrollo334.json"


def design(z):
    a = [
        z[k]
        for k in (
            "p",
            "floor",
            "hardMin",
            "lateP",
            "lateMin",
            "quality",
            "confidence",
            "shortfall",
            "sd",
            "q90",
            "oldlow",
            "low",
            "late",
            "stop",
            "width",
            "sign",
            "diffuse",
            "trend",
        )
    ]
    t = z["t"]
    a.extend(
        [abs(t - z["clock"]), abs(z["density"] - z["hard"]), z["pmax"] - z["floor"]]
    )
    events = np.column_stack(a)
    d = [
        z[k]
        for k in (
            "risk8",
            "riskMax",
            "riskMin",
            "t",
            "clock",
            "baseNet",
            "ordinal",
            "hard",
            "density",
            "upper",
        )
    ]
    d.extend(
        [abs(t - 8), abs(z["clock"] - 8), z["ordinal"] - t, z["hard"] - z["density"]]
    )
    return events, np.column_stack([*a, *d])


def robust_fit(x, y, mask):
    a = x[mask]
    mu = a.mean(0)
    sd = a.std(0).clip(0.03)
    m = np.column_stack([np.ones(len(a)), ((a - mu) / sd).clip(-3.0, 3.0)])
    w = np.zeros(m.shape[1])
    ridge = np.diag([0.0] + [35.0] * (len(w) - 1))
    for _ in range(16):
        v = 0.22 / np.maximum(0.22, abs(y[mask] - m @ w))
        w = np.linalg.solve((m.T * v) @ m + ridge, m.T @ (v * y[mask]))
    return {"n": len(a), "weights": w.tolist(), "mu": mu.tolist(), "sd": sd.tolist()}


def adjust(x, model):
    w = np.asarray(model["weights"])
    return np.clip(
        w[0] + ((x - model["mu"]) / model["sd"]).clip(-3, 3) @ w[1:], -0.48, 0.48
    )


def learned(z, y, mask):
    e, t = design(z)
    use = mask & z["geom"].astype(bool) & (z["clock"] >= 4.8)
    active = use & np.isfinite(y)
    older = z["admitted"].astype(bool)
    band = active & (z["clock"] > 5.75) & (z["t"] > 5.5)
    fit_old = band & older
    return {
        "event": fit(e, np.isfinite(y), use),
        "side": fit(t, y >= 8, band),
        "old": robust_fit(t, y - z["t"], fit_old),
        "new": robust_fit(t, y - z["clock"], band),
        "time": fit(t, abs(z["clock"] - y) < 0.50, active),
    }


def estimates(z, model):
    e, t = design(z)
    event = score(e, model["event"])
    side = score(t, model["side"])
    timing = score(t, model["time"])
    stable = (
        z["geom"].astype(bool)
        & (z["t"] >= 6.20)
        & (z["clock"] >= 6.10)
        & (z["clock"] <= 9.25)
    )
    oldshift = adjust(t, model["old"]) * stable
    new = z["clock"] + adjust(t, model["new"])
    return {
        "event": event,
        "side": side,
        "timing": timing,
        "shift": oldshift,
        "new": new,
    }


def eligible(z):
    return (
        z["geom"].astype(bool)
        & z["available"].astype(bool)
        & ~z["veto"].astype(bool)
        & (z["late"] > 0.65)
        & (z["width"] < 1.2)
        & (z["oldlow"] > 0.60)
        & (z["stop"] < 0.35)
        & (z["clock"] >= 6.40)
        & (z["clock"] <= 9)
        & (z["t"] >= 6.0)
        & (z["sd"] < 0.60)
    )


def gate(z, v, level):
    threshold, rank, agreement, uncertainty = level
    optical = eligible(z)
    event = (
        (v["event"] >= threshold)
        & (z["p"] >= 0.90)
        & (z["floor"] >= 0.62)
        & (z["lateP"] >= 0.7)
        & (z["shortfall"] < 0.094)
        & (z["hardMin"] > 0.60)
    )
    time = (
        (v["timing"] >= rank)
        & (abs(z["t"] - v["new"]) < agreement)
        & (z["q90"] < uncertainty)
        & (z["sd"] < 0.45)
    )
    return optical & event & time, np.select(
        [~optical, ~event, ~time],
        ["elegibilidad", "cruce", "tiempo"],
        default="adicional",
    )


def internal(z, v, config):
    old = z["admitted"].astype(bool)
    veto = old & z["light"].astype(bool) & (z["t"] >= 3.0)
    accept, reason = gate(z, v, config["level"])
    base = z["t"] + config["amplitude"] * v["shift"]
    t = np.where(old, base, v["new"]).clip(0.01, 9.9)
    keep = (old & ~veto) | (~old & accept & config["expand"])
    reason = np.select(
        [veto, old, accept & ~keep], ["luz", "previa", "sin permiso"], default=reason
    )
    return keep, t, reason


def classification(t, v, limit):
    # Si la polaridad del clasificador contradice la fecha, no se afirma un lado.
    lo = (t < 8) & ((v["side"] <= 1 - limit) | (t < 6.25))
    hi = (t >= 8) & (v["side"] >= limit)
    return np.select([lo, hi], [-1, 1], default=0)


def scale(z):
    return np.clip(z["q90"], 0.40, 1.15)


def decide(z, config):
    if {
        "T",
        "seed",
        "key",
        "format",
        "arm",
        "g",
        "label",
        "target",
        "y",
        "ceiling",
    }.intersection(z):
        raise ValueError("Se recibieron variables del simulador")
    v = estimates(z, config["model"])
    keep, t, reason = internal(z, v, config)
    side = classification(t, v, config["limit"])
    radius = np.where(t < 6.20, config["early"], scale(z) * config["late"])
    lo = np.maximum(0.0, t - radius)
    hi = np.minimum(9.9, t + radius)
    # El intervalo de una decisión ambigua también debe incluir el límite.
    lo = np.where(side == 0, np.minimum(lo, 8.0), lo)
    hi = np.where(side == 0, np.maximum(hi, 8.0), hi)
    return {
        "keep": keep,
        "t": t,
        "route": reason,
        "lo": lo,
        "hi": hi,
        "side": side,
        "p8": v["side"],
        "event": v["event"],
        "timing": v["timing"],
    }


@lru_cache(None)
def parameters():
    return json.loads(CONFIG.read_text())

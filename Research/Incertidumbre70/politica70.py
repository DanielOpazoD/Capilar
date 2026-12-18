"""Regla de rescate exclusiva para dos relojes lentos tras una abstención."""

import json

import numpy as np
from capas66 import sha
from confirmar69 import guard
from decision69 import describe

from banco70 import HERE
from bandas70 import components, intervals

POLICY = HERE / "Politica.json"


def sources():
    guard()
    names = [
        "Plan.md",
        "Contrastes.md",
        "RevisionB.md",
        "PoliticaA.json",
        "PoliticaB.json",
        "RevisionC.md",
        "seguridad70.py",
        "pruebas70.py",
        "banco70.py",
        "referencia70.py",
        "extraer70.py",
        "entrenar70.py",
        "red70.py",
        "paquete70.py",
        "Entrenamiento.json",
        "inferir70.py",
        "lotes70.py",
        "bandas70.py",
        "politica70.py",
        "calibrar70.py",
        "lector70.py",
        "evaluar70.py",
        "margen70.py",
        *[f"pesos/color{i}.npz" for i in range(3)],
    ]
    return {k: sha(HERE / k) for k in names}


def checked():
    p = json.loads(POLICY.read_text())
    if p["sources"] != sources():
        raise ValueError("Política o archivos modificados")
    return p


def profile(v, s):
    a = describe(v)
    z = np.array(s["z"])
    b = components(s)
    t, lo, hi, sd = b["t"]
    old = a["t90"]
    w = s["sample"]
    snr = min(w["first"][0], w["first"][0] - w["end"][0]) / max(0.5, w["noise"][0])
    strength = float(0.7 * (0.75 * z.mean() + 0.25 * z.min()) + 0.30 * a["score"])
    amp = float(np.mean(s["size"]))
    # Este estrato para calibración se determina antes de ver la verdad de la película.
    qualifies = (
        snr > 4
        and v["drop"] > 0.26
        and t >= 5.8
        and old >= 5.6
        and abs(t - old) <= 1.0
        and sd < 0.60
        and amp > 9.0
    )
    return dict(
        t=t,
        old=old,
        t90=0.65 * t + 0.35 * old,
        amp=amp,
        snr=snr,
        p=b,
        reliable=bool(qualifies),
        tier=bool(qualifies and strength > 1.50),
        value=strength,
    )


def expanded(a, s):
    """Aumentar la escala superior ante residuos contradictorios y cambios por debajo del ruido."""
    w = s["sample"]
    p = a["p"].copy()
    d, lo, hi, std = p["d"]
    r = np.array(w["end"]) / np.maximum(1.0, w["first"])
    drift = max(0.0, max(r[0], r[2], r[3]) - d)
    slope = max(0.0, w["noise"][2] - w["tail"][2]) / max(1.0, w["first"][2])
    p["d"] = [d, lo, hi + drift + slope, std]
    return p


def decide(v, s, cfg):
    if v is None or s is None:
        return None, "sin seguimiento"
    if not cfg["enabled"]:
        return None, "regla inactiva"
    a = profile(v, s)
    if not a["tier"]:
        return None, "evidencia o concordancia insuficiente"
    if v["interrupted"] or v["support"] < 12 or abs(v["delta"]) > 0.30 or v["visible"] < 0.82:
        return None, "seguimiento dudoso"
    if v["stable"] > 2.5 or v["clip"] > 0.18 or v["regions"] < 9:
        return None, "referencia óptica débil"
    if a["value"] <= cfg["threshold"]:
        return None, "riesgo de detención"
    if abs(a["t"] - a["old"]) > 0.50 or max(a["t"], a["old"]) > 9.45:
        return None, "relojes discordantes"
    w = s["sample"]
    if w["first"][0] > 1.25 * a["amp"]:
        return None, "excursión óptica excesiva"
    if (
        w["tail"][2] <= max(0.20, w["noise"][2])
        or w["regions"][2] < 9
        or min(w["first"][1:3]) < 4
        or abs(w["end"][2]) > 0.20 * w["first"][2]
    ):
        return None, "falange y pulpejo discordantes"
    # Dos testigos independientes del reloj conservan simultáneamente un residuo positivo.
    if all(w["end"][j] > max(0.5, w["noise"][j]) for j in (0, 2)):
        return None, "residuo visible en ambas señales"
    b = intervals(expanded(a, s), cfg["tier"])
    if b["d"]["upper"] >= 0.10 - cfg["reserve"]:
        return None, "déficit incierto"
    if b["g"]["upper"] >= 0.17 * a["amp"]:
        return None, "residuo verde incierto"
    if b["t"]["upper"] >= 9.9:
        return None, "plazo insuficiente"
    return dict(
        t90=a["t90"],
        onset=v["start"],
        at=v["start"] + 9.90,
        greenMax=b["g"]["upper"],
        deficitMax=b["d"]["upper"],
    ), "propuesta"

"""Extensión lenta. Sin semilla, etiquetas, información de hermanos ni acceso a la duración."""

import json

import banco70
import numpy as np
from capas66 import sha
from politica70 import checked as rule70
from politica70 import profile

from banco71 import HERE
from bandas71 import summarize
from espectro71 import coherent
from historico71 import eligible

POLICY = HERE / "Politica.json"


def sources():
    rule70()
    names = [
        "Plan.md",
        "Diseno.md",
        "banco71.py",
        "textura71.py",
        "extraer71.py",
        "paquete71.py",
        "red71.py",
        "entrenar71.py",
        "inferir71.py",
        "Entrenamiento.json",
        "historico71.py",
        "lotes71.py",
        "referencia71.py",
        "bandas71.py",
        "politica71.py",
        "seleccion71.py",
        "lector71.py",
        "evaluar71.py",
        "registro71.py",
        "controles71.py",
        "pruebas71.py",
        "sensibilidad71.py",
        "adversos71.py",
        "Seleccion.md",
        "Espectro.md",
        "espectro71.py",
        *[f"pesos/color{i}.npz" for i in range(3)],
    ]
    return {**{name: sha(HERE / name) for name in names}, "70C": sha(banco70.HERE / "Politica.json")}


def checked():
    p = json.loads(POLICY.read_text())
    if sources() != p["sources"]:
        raise ValueError("No coincide el registro del experimento cerrado")
    return p


def measures(v, s, q):
    old = profile(v, s)
    out = summarize(q)
    z = np.array(q["z"])
    t, tl, tu, std = out["t"]
    mid = 0.60 * t + 0.25 * old["t"] + 0.15 * old["old"]
    spread = max(t, old["t"], old["old"]) - min(t, old["t"], old["old"])
    d, dl, du, ds = out["d"]
    g, gl, gu, gs = out["g"]
    m, ml, mu, ms = out["m"]
    # Separación de las predicciones de cámara relativas al mismo punto de observación.
    cf = np.array(q["camera"])
    observed = np.array(q["measured"])
    err = np.abs(cf - observed[:, None])
    tail = err[-5:].mean(0)
    delta = float(tail[1] - tail[0])
    sep = float((cf[-5:, 1] - cf[-5:, 0]).mean())
    null = float(err[:10, 2].mean() - err[:10, 0].mean())
    w = s["sample"]
    n = np.maximum(0.5, w["noise"])
    den = np.maximum(4.0, w["first"])
    shift = np.array(w["end"]) / den
    adjusted = q["last"][3] / max(4.0, q["first"][3])
    raw = float(np.median([shift[0], shift[2], shift[3], adjusted]))
    change = float(np.median(np.array(w["tail"]) / n))
    strength = float(0.8 * z.mean() + 0.2 * z.min())
    return dict(
        t90=mid,
        t=t,
        spread=spread,
        sd=std,
        z=strength,
        worst=float(z.min()),
        old=old["value"],
        snr=old["snr"],
        d=d,
        g=g,
        m=m,
        sup=d + du,
        gsup=g + gu,
        msup=m + mu,
        sep=sep,
        margin=delta,
        null=null,
        raw=raw,
        change=change,
        legacy=old["t90"],
        noise=float(np.median(n)),
        risk=float(max(shift[0], shift[2], adjusted)),
    )


def screen(v, s, q, a):
    if (
        v["visible"] < 0.82
        or v["support"] < 12
        or v["stable"] > 2.5
        or v["clip"] > 0.18
        or abs(v["delta"]) > 0.30
    ):
        return "seguimiento"
    if v["regions"] < 9 or v["drop"] < 0.22 or a["snr"] < 4 or min(s["sample"]["first"][:3]) < 3.0:
        return "contraste"
    if a["spread"] > 0.85 or a["sd"] > 0.55 or not 5.7 <= a["t90"] <= 9.35:
        return "relojes"
    if a["null"] < 0.5 or a["sep"] < 0.10:
        return "contrafactuales"
    if a["raw"] > 0.11 or q["changeRegions"][3] < 9 or a["risk"] > 0.28:
        return "residuo observado"
    if a["d"] > 0.080 or a["m"] > 0.075 or a["z"] < 0.45:
        return "residuo estimado"
    return None


def evidence(a):
    return float(
        0.62 * a["z"]
        + 0.28 * a["old"]
        + 0.10 * (0.10 - a["sup"]) / 0.025
        + 0.18 * np.clip(a["margin"], -1.0, 1.0)
        - 0.35 * a["spread"]
    )


def decide(v, s, q, cfg):
    if not eligible(v, s):
        return None, "sin evidencia inicial"
    if not q:
        return None, "sin textura"
    a = measures(v, s, q)
    why = screen(v, s, q, a)
    if why:
        return None, why
    if not coherent(q["spectrum"]):
        return None, "cambio de color incompatible"
    # Estas dos cotas internas son rasgos del modelo, no intervalos de garantía individual.
    if a["sup"] >= 0.095 or a["msup"] >= 0.090:
        return None, "incertidumbre del déficit"
    if a["z"] < 2.40 or a["old"] < 1.50 or a["risk"] > 0.20:
        return None, "desacuerdo entre lectores"
    value = evidence(a)
    if value < cfg["threshold"]:
        return None, "margen insuficiente"
    return dict(t90=a["t90"], onset=v["start"], at=v["start"] + 9.9, evidence=value), "adicional"

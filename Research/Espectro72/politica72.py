"""Extensión de la cadena 71 para videos seguidos durante 9,90 segundos."""

import json

import politica71
from capas66 import sha
from historico71 import eligible

from banco72 import HERE
from senales72 import describe

POLICY = HERE / "Politica.json"


def sources():
    politica71.checked()
    paths = [
        "Plan.md",
        "Diseno.md",
        "Seleccion.md",
        "Entrenamiento.json",
        "Aislamiento.json",
        *[
            name + "72.py"
            for name in (
                "aislamiento",
                "banco",
                "referencia",
                "extraer",
                "red",
                "entrenar",
                "inferir",
                "pesos",
                "lotes",
                "lector",
                "perturbar",
                "senales",
                "limites",
                "politica",
                "seleccion",
                "evaluar",
                "pruebas",
            )
        ],
        *[f"pesos/color{i}.npz" for i in range(9)],
    ]
    return {**{s: sha(HERE / s) for s in paths}, "71": sha(politica71.POLICY)}


def checked():
    cfg = json.loads(POLICY.read_text())
    if sources() != cfg["sources"]:
        raise ValueError("Los archivos no coinciden con el protocolo cerrado")
    return cfg


def decide(v, s, q, h, cfg):
    if not eligible(v, s) or not h or not q:
        return None, "sin evidencia inicial"
    a = describe(v, s, q, h)
    why = screen(a)
    if why:
        return None, why
    z = evidence(a)
    if z < cfg["threshold"]:
        return None, "margen insuficiente"
    return dict(t90=clock(a), at=v["start"] + 9.9, onset=v["start"], evidence=z), "adicional"


def clock(a):
    return 0.4 * a["time"] + 0.4 * a["t"] + 0.2 * a["legacy"]


def screen(a):
    if (
        a["visible"] < 0.82
        or a["support"] < 12
        or a["stable"] > 2.5
        or a["clip"] > 0.18
        or a["delta"] > 0.30
    ):
        return "seguimiento"
    if a["regions"] < 9 or a["drop"] < 0.22 or a["snr"] < 4 or a["initial"] < 3 or a["count"] < 9:
        return "contraste"
    if (
        a["width"] > 0.85
        or a["spread"] > 1.25
        or a["delay"] > 0.55
        or not -1.80 <= a["gap"] <= 0
        or not 5.7 <= a["time"] <= 9.1
        or not 5.7 <= clock(a) <= 9.1
    ):
        return "relojes"
    if a["risk"] >= 0.2 or a["raw"] > 0.11 or a["d"] > 0.085 or a["m"] > 0.080:
        return "residuo"
    if (
        a["pulp"] < -0.60
        or a["relative"] < -0.60
        or a["shaft"] < -1
        or abs(a["mismatch"]) > 1.1
        or abs(a["blue"]) > 0.12
    ):
        return "cromatismo"
    # Riesgo estimado de confundir una detención. El objetivo de aprendizaje sigue siendo T90.
    if max(a["rbSup"], a["greenSup"]) > 0.11 or a["rgbSup"] >= 0.11:
        return "incertidumbre espectral"
    if min(a["rb"], a["green"], a["rgb"]) <= 0 or a["z"] < 1.25 or a["old"] < 0.75:
        return "desacuerdo"
    return None


def evidence(a):
    return 0.30 * a["rb"] + 0.20 * a["green"] + 0.30 * a["rgb"] + 0.20 * a["contrast"]

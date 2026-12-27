"""Filtro de rescate para investigación. Se conserva 71 como referencia y se abstiene por defecto."""

import json

from capas66 import sha
from politica_b72 import FROZEN, verify

from banco73 import HERE

POLICY = HERE / "Politica.json"


def sources():
    files = [
        "Plan.md",
        "Diseno.md",
        "Control.md",
        "Seleccion.md",
        "Entrenamiento.json",
        "Pruebas.json",
        "Dockerfile.entrenamiento",
    ]
    files += [
        name + "73.py"
        for name in (
            "banco",
            "datos",
            "control",
            "red",
            "entrenar",
            "nodo",
            "validar",
            "preparar",
            "inferir",
            "evidencia",
            "politica",
            "seleccion",
            "lector",
            "evaluar",
            "ordenar",
            "prefijo",
        )
    ]
    files += [f"pesos/color{i}.npz" for i in range(33)]
    return {"72B": sha(FROZEN), **{k: sha(HERE / k) for k in files}}


def check():
    verify()
    cfg = json.loads(POLICY.read_text())
    if cfg["sources"] != sources():
        raise ValueError("Cambio después del cierre")
    return cfg


def reason(x):
    if x is None:
        return "sin acceso"
    if (
        x["quality"] < 0.75
        or x["clip"] > 0.18
        or x["stable"] > 2.5
        or x["support"] < 12
        or x["delta"] > 0.30
    ):
        return "geometría"
    if x["regions"] < 9 or x["drop"] < 0.22 or x["first"] < 3 or x["snr"] < 4:
        return "contraste"
    if (
        x["residual"] >= 0.095
        or x["upper"] >= 0.090
        or x["raw"] > 0.11
        or x["risk"] > 0.20
    ):
        return "residuo"
    if (
        x["offset"] > 0.4
        or x["shift"] > 0.35
        or x["span"] > 0.50
        or x["dispersion"] > 1.40
        or x["change"] > 0.45
    ):
        return "desacuerdo temporal"
    if x["unct"] > 0.30 or not 5.75 <= x["clock"] <= 9.15:
        return "incertidumbre temporal"
    if (
        min(x["rgb"], x["green"], x["previous"]) < 0.85
        or x["primary"] < 1.8
        or x["robust"] < 0.75
    ):
        return "evidencia insuficiente"
    return None


def strength(x):
    return 0.65 * x["rb"] + 0.35 * x["spectral"]


def decide(x, start, cfg):
    why = reason(x)
    if why:
        return None, why
    if not cfg["enabled"] or strength(x) < cfg["threshold"] or x["rb"] < cfg["floor"]:
        return None, "margen rojo-azul"
    return dict(
        t90=x["clock"], at=start + 9.9, onset=start, evidence=strength(x)
    ), "adicional"

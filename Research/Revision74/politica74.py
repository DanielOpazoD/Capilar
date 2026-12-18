"""Cierre previo a evaluación. El lector no recibe duración real, modalidad ni grupo."""

import json

from capas66 import sha
from politica_b73 import FROZEN as previous
from politica_b73 import verify

from banco74 import HERE
from evidencia74 import review

FROZEN = HERE / "Politica.json"


def sources():
    verify()
    files = (
        "Plan.md",
        "Diseno.md",
        "Criterios.md",
        "banco74.py",
        "cohorte74.py",
        "datos74.py",
        "entrenar74.py",
        "red74.py",
        "inferir74.py",
        "evidencia74.py",
        "base74.py",
        "historico74.py",
        "luces74.py",
        "negativos74.py",
        "lecturas74.py",
        "comparar74.py",
        "evaluar74.py",
        "politica74.py",
        "lector74.py",
        "gemelos74.py",
        "intervencion74.py",
        "Entrenamiento.json",
        "Pruebas.json",
    )
    return {"73B": sha(previous), **{k: sha(HERE / k) for k in files}}


def check():
    if json.loads(FROZEN.read_text()) != sources():
        raise ValueError("Cambió el protocolo cerrado de 74")


def veto(q, x):
    if not x:
        return "sin señal utilizable"
    if (
        q["quality"] < 0.75
        or q["clip"] > 0.18
        or q["delta"] > 0.3
        or q["regions"] < 9
        or q["support"] < 12
    ):
        return "seguimiento"
    if q["legacy"] < 2.90:
        return "evidencia previa"
    if (
        not 1 <= x["t"] <= 9.5
        or abs(x["t"] - q["t"]) > 0.65
        or abs(x["t"] - q["old"]) > 1.0
    ):
        return "relojes previos"
    if x["width"] > 0.90 or x["error"] > 0.34 or x["span"] > 0.35 or x["offset"] > 0.30:
        return "dispersión temporal"
    if x["upper"] >= 0.075 or x["terminal"] > 0.07 or x["crossing"] < 0.70:
        return "residuo o pausa"
    if x["evidence"] < 3.30 or x["stress"] < 2.85 or x["shift"] > 0.20:
        return "iluminación"
    # El contraste rojo-azul de 72 fue entrenado en lentos. Se exige más respaldo para tiempos largos.
    if x["rb"] < (0.20 if x["t"] < 4 else 1.0) or min(x["rgb"], x["green"]) < 0.25:
        return "color"
    return None


def decide(old, q, x, t73):
    if old:
        if x is None:
            return old, "sin revisión"
        t = review(x, old, q["start"], "prudente")
        weight = 0.75 if old["t90"] < 5.5 else 0.50
        # Conservar el momento de emisión para contabilizar anticipos. La estimación revisada solo está al cierre.
        z = weight * t + (1 - weight) * t73
        point = dict(old, t90=z, reviewAt=max(old["at"], q["start"] + 9.90))
        point.pop("uncertainty", None)
        return point, "revisión"
    reason = veto(q, x)
    if reason:
        return None, reason
    t = q["start"]
    return dict(
        t90=x["t"], onset=t, at=t + 9.9, reviewAt=t + 9.9, evidence=x["evidence"]
    ), "adicional"


if __name__ == "__main__":
    with FROZEN.open("x") as f:
        json.dump(sources(), f, indent=2)
        f.write("\n")

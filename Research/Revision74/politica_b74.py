"""Segundo control. Una cifra adicional debe sobrevivir a dos explicaciones ópticas tempranas."""

import json

from capas66 import sha

from banco74 import HERE
from politica74 import check

FROZEN = HERE / "PoliticaB.json"


def sources():
    check()
    return {
        f: sha(HERE / f)
        for f in (
            "PlanB.md",
            "Politica.json",
            "LuzTemprana.json",
            "Intervencion.json",
            "luz_temprana74.py",
            "sensibilidad74.py",
            "politica_b74.py",
            "lector_b74.py",
            "evaluar_b74.py",
            "controles_b74.py",
            "confirma74.py",
        )
    }


def verify():
    if json.loads(FROZEN.read_text()) != sources():
        raise ValueError("Cambio tras el cierre de la segunda regla")


def robust(point, retests):
    if len(retests) != 2:
        raise ValueError("Falta una ventana de luz")
    return all(
        v["vote"] >= 1.2
        and v["upper"] < 0.075
        and v["width"] <= 0.95
        and abs(v["t"] - point["t90"]) < 0.50
        for v in retests
    )


if __name__ == "__main__":
    with FROZEN.open("x") as stream:
        json.dump(sources(), stream, indent=2)
        stream.write("\n")

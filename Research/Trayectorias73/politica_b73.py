"""Segunda política. La decisión reutiliza los filtros y el reloj del examen anterior."""

import json

from capas66 import sha

from banco73 import HERE
from politica73 import POLICY, check, decide

FROZEN = HERE / "PoliticaB.json"


def sources():
    check()
    paths = [
        POLICY,
        *(
            HERE / p
            for p in (
                "PlanB.md",
                "confirma73.py",
                "politica_b73.py",
                "evaluar_b73.py",
                "lector_b73.py",
                "Resultados.json",
                "Contraste.json",
                "Pares-examen.json",
                "Prefijo-examen.json",
            )
        ),
    ]
    return {p.name: sha(p) for p in paths}


def verify():
    if json.loads(FROZEN.read_text()) != sources():
        raise ValueError("Cambio después del cierre de 73B")


def propose(x, start):
    event, why = decide(x, start, dict(enabled=True, floor=1.50, threshold=1.70))
    if event is None:
        return None, why
    if x["width"] > 0.65:
        return None, "distribución temporal amplia"
    if x["primary"] <= 3 or x["robust"] < 1.80:
        return None, "sensible al cambio de luz"
    return event, why


if __name__ == "__main__":
    with FROZEN.open("x") as handle:
        json.dump(sources(), handle, indent=2)
        handle.write("\n")

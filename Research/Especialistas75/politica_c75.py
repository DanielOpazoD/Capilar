"""Regla de seguridad adicional. Solo puede retirar ampliaciones del segundo detector."""

import json

from capas66 import sha

from bancos75 import HERE
from politica_b75 import FROZEN as B
from politica_b75 import verify as first

FROZEN = HERE / "PoliticaC.json"


def sources():
    first()
    return {
        "75B": sha(B),
        **{
            k: sha(HERE / k)
            for k in (
                "PlanC.md",
                "politica_c75.py",
                "contraluz75.py",
                "evaluar_c75.py",
                "lector_c75.py",
            )
        },
    }


def verify():
    if json.loads(FROZEN.read_text()) != sources():
        raise ValueError("Fallo de integridad en 75C")


if __name__ == "__main__":
    with FROZEN.open("x") as f:
        json.dump(sources(), f, indent=2)
        f.write("\n")

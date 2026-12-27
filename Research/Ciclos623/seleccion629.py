"""Aplicar el mismo balance y las mismas restricciones de la primera evaluación."""

import json

from decision628 import MODES
from referencia625 import WORK
from seleccion627 import choose as original

OPTIONS = ("621", *MODES)


def choose(report):
    return original(report, options=OPTIONS)


if __name__ == "__main__":
    result = choose(json.loads((WORK / "Resultados629.json").read_text()))
    print(json.dumps(result, indent=2))
    (WORK / "Decision629.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )

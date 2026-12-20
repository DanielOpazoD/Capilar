"""Integridad del lector y de las reglas antes de abrir los exámenes."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stamp():
    inputs = [
        HERE / x
        for x in (
            "Plan.md",
            "Decision.md",
            "Politica.json",
            "selector.npz",
            "Entrenamiento.json",
            "entorno.sh",
            "banco81.py",
            "capturar81.py",
            "datos81.py",
            "entrenar81.py",
            "inferir81.py",
            "red81.py",
            "tejido81.py",
            "selector81.py",
            "politica81.py",
            "sellar81.py",
            "lector81.py",
            "evaluar81.py",
            "diagnostico/competir.py",
            "simulador/banco81.py",
            "simulador/inversion81.py",
        )
    ]
    inputs += [HERE / "pesos" / ("color%d.npz" % i) for i in range(12)]
    return {str(p.relative_to(HERE)): sha(p) for p in inputs}


def verify():
    from validar import verify as prior

    prior()
    if stamp() != json.loads((HERE / "Sello.json").read_text()):
        raise ValueError("Fuentes o pesos diferentes del lector fijado")


if __name__ == "__main__":
    with (HERE / "Sello.json").open("x") as f:
        json.dump(stamp(), f, indent=1)
    verify()

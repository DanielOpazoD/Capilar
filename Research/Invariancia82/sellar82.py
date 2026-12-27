"""Verificar la política antes de evaluar por primera vez cada brazo."""

import json
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent


def stamp():
    names = (
        "Plan.md Decision.md Politica.json selector.npz Entrenamiento.json entorno.sh "
        "red82.py entrenar82.py banco82.py capturar82.py datos82.py inferir82.py "
        "selector82.py politica82.py lector82.py sellar82.py evaluar82.py "
        "simulador/peliculas82.py auditoria/pares.py Control.md desafio82_eval.py simulador/desafio82.py"
    ).split()
    names += ["pesos/color%d.npz" % i for i in range(12)]
    return {s: hashlib.sha256((HERE / s).read_bytes()).hexdigest() for s in names}


def verify():
    from sellar81 import verify as prior

    prior()
    if stamp() != json.loads((HERE / "Sello.json").read_text()):
        raise ValueError("Cambios en código, pesos o decisión de Capilar 82")


if __name__ == "__main__":
    data = stamp()
    with (HERE / "Sello.json").open("x") as f:
        json.dump(data, f, indent=1)
    verify()

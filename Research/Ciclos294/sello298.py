"""Sellar lector, protocolo y pesos antes de evaluar. Comprobar también la cadena previa."""

import hashlib
import json
import sys
from pathlib import Path

import sello292

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello298.json"


def sources():
    names = [
        "Protocolo.md",
        "Decision.md",
        "entorno.sh",
        "generar.sh",
        "preparar.sh",
        "banco299.py",
        "preparar299.py",
        "train294.py",
        "luz295.py",
        "plano296.py",
        "red297.py",
        "regla298.py",
        "Desarrollo298.json",
        "lector298.py",
        "sello298.py",
        "optica299.py",
        "evaluar299.py",
        "../Ciclos288/Sello292.json",
        "nube/matrices.json",
        "nube/entrenar294.py",
    ]
    names += [f"nube/pesos/color{i}.{ext}" for i in range(8) for ext in ("npz", "json")]
    return {k: hashlib.sha256((ROOT / k).read_bytes()).hexdigest() for k in names}


def verify():
    sello292.verify()
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Sello 298 inválido")


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=2)
            f.write("\n")
    verify()
    print("Sellos 286, 292 y 298 correctos")

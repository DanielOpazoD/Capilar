"""Sellar lector, protocolo y pesos antes de evaluar. Comprobar también la cadena previa."""

import hashlib
import json
import sys
from pathlib import Path

import sello298

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello304.json"


def sources():
    names = [
        "Protocolo.md",
        "Decision.md",
        "entorno.sh",
        "generar.sh",
        "preparar.sh",
        "banco305.py",
        "preparar305.py",
        "train300.py",
        "senales301.py",
        "riesgo303.py",
        "riesgo303.npz",
        "regla304.py",
        "Desarrollo304.json",
        "lector304.py",
        "sello304.py",
        "optica305.py",
        "evaluar305.py",
        "archivo305.py",
        "../Ciclos294/Sello298.json",
        "nube/matrices.json",
        "nube/entrenar300.py",
    ]
    names += [f"nube/pesos/color{i}.{ext}" for i in range(8) for ext in ("npz", "json")]
    return {k: hashlib.sha256((ROOT / k).read_bytes()).hexdigest() for k in names}


def verify():
    sello298.verify()
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Sello 304 inválido")


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=2)
            f.write("\n")
    verify()
    print("Sellos 286, 292, 298 y 304 correctos")

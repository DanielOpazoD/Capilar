"""Integridad acumulada de los lectores de investigación hasta 322."""

import hashlib
import json
import sys
from pathlib import Path

import sello316

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello322.json"


def sources():
    names = [
        "../Ciclos312/Sello316.json",
        "../Ciclos312/Tomas317.csv",
        "Protocolo.md",
        "Decision.md",
        "entorno.sh",
        "generar.sh",
        "preparar.sh",
        "banco323.py",
        "preparar323.py",
        "gemelos.sh",
        "gemelos318.py",
        "Gemelos318.json",
        "centro318.py",
        "Centro318.json",
        "comprimir319.py",
        "Compresion319.json",
        "train318.py",
        "pesos318.py",
        "nube/entrenar318.py",
        "nube/preparar318.py",
        "nube/matrices.json",
        "senal321.py",
        "desarrollo320.py",
        "regla322.py",
        "Desarrollo322.json",
        "lector322.py",
        "entradas323.py",
        "evaluar323.py",
        "sello322.py",
        "pruebas322.py",
    ]
    names.extend(
        f"nube/pesos/color{i}.{ext}" for i in range(8) for ext in ("npz", "json")
    )
    return {k: hashlib.sha256((ROOT / k).read_bytes()).hexdigest() for k in names}


def verify():
    sello316.verify()
    if json.loads(TARGET.read_text()) != sources():
        raise ValueError("Hay cambios respecto al lector 322 congelado")


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            f.write(json.dumps(sources(), indent=2) + "\n")
    verify()
    print("Cadena de sellos verificada hasta 322")

"""Integridad acumulada de los lectores de investigación hasta 334."""

import hashlib
import json
import sys
from pathlib import Path

import sello328

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello334.json"


def sources():
    names = [
        "../Ciclos324/Sello328.json",
        "../Ciclos324/Tomas329.csv",
        "../Ciclos282/metricas287.py",
        "Protocolo.md",
        "Decision.md",
        "entorno.sh",
        "generar.sh",
        "preparar.sh",
        "banco335.py",
        "preparar335.py",
        "entradas335.py",
        "codec330.py",
        "codec330.sh",
        "codec330Matriz.py",
        "codec330Perfiles.py",
        "reto330.py",
        "banco330.py",
        "train330.py",
        "pesos330.py",
        "nube/entrenar330.py",
        "nube/matrices.json",
        "senal331.py",
        "archivo333.py",
        "entrada334.py",
        "regla334.py",
        "calibrar334.py",
        "Desarrollo334.json",
        "lector334.py",
        "evaluar335.py",
        "sello334.py",
        "pruebas334.py",
        "informe335.py",
    ]
    names.extend(
        f"nube/pesos/color{i}.{ext}" for i in range(8) for ext in ("npz", "json")
    )
    return {k: hashlib.sha256((ROOT / k).read_bytes()).hexdigest() for k in names}


def verify():
    sello328.verify()
    if json.loads(TARGET.read_text()) != sources():
        raise ValueError("Hay cambios respecto al lector 334 congelado")


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            f.write(json.dumps(sources(), indent=2) + "\n")
    verify()
    print("Cadena de sellos verificada hasta 334")

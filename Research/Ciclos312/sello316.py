"""Integridad acumulada de los lectores de investigación hasta 316."""

import hashlib
import json
import sys
from pathlib import Path

import sello310

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello316.json"


def sources():
    names = [
        "Protocolo.md",
        "Decision.md",
        "Desarrollo316.json",
        "entorno.sh",
        "preparar.sh",
        "generar.sh",
        "banco317.py",
        "preparar317.py",
        "tejido312.py",
        "registro313.py",
        "extraer314.py",
        "train312.py",
        "senal315.py",
        "regla316.py",
        "lector316.py",
        "rutas317.py",
        "copias317.py",
        "evaluar317.py",
        "pruebas316.py",
        "desarrollo315.py",
        "sello316.py",
        "nube/preparar312.py",
        "nube/entrenar312.py",
        "nube/matrices.json",
        "../Ciclos306/Sello310.json",
        "../Ciclos306/Tomas311.csv",
        "../Ciclos306/informe311.py",
    ]
    names.extend(
        f"nube/pesos/color{i}.{ext}" for i in range(8) for ext in ("npz", "json")
    )
    return {k: hashlib.sha256((ROOT / k).read_bytes()).hexdigest() for k in names}


def verify():
    sello310.verify()
    if json.loads(TARGET.read_text()) != sources():
        raise ValueError("Hay cambios respecto al lector 316 congelado")


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            f.write(json.dumps(sources(), indent=2) + "\n")
    verify()
    print("Cadena de sellos verificada hasta 316")

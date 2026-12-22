"""Integridad acumulada de los lectores de investigación hasta 328."""

import hashlib
import json
import sys
from pathlib import Path

import sello322

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello328.json"


def sources():
    names = [
        "../Ciclos318/Sello322.json",
        "../Ciclos318/Tomas323.csv",
        "Protocolo.md",
        "Decision.md",
        "entorno.sh",
        "generar.sh",
        "preparar.sh",
        "banco329.py",
        "preparar329.py",
        "entradas329.py",
        "codec324.py",
        "codec324.sh",
        "codecMatriz.py",
        "codecPerfiles.py",
        "rgb324.py",
        "train324.py",
        "pesos324.py",
        "nube/entrenar324.py",
        "nube/matrices.json",
        "senal326.py",
        "desarrollo327.py",
        "calibrar328.py",
        "regla328.py",
        "Desarrollo328.json",
        "lector328.py",
        "evaluar329.py",
        "archivo329.py",
        "sello328.py",
        "pruebas328.py",
        "informe329.py",
        "../Ciclos282/metricas287.py",
    ]
    names.extend(
        f"nube/pesos/color{i}.{ext}" for i in range(8) for ext in ("npz", "json")
    )
    return {k: hashlib.sha256((ROOT / k).read_bytes()).hexdigest() for k in names}


def verify():
    sello322.verify()
    if json.loads(TARGET.read_text()) != sources():
        raise ValueError("Hay cambios respecto al lector 328 congelado")


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            f.write(json.dumps(sources(), indent=2) + "\n")
    verify()
    print("Cadena de sellos verificada hasta 328")

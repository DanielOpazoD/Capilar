"""Verificar el protocolo, el código, la calibración y los pesos de todas las redes."""

import hashlib
import json
import sys
from pathlib import Path

import sello304

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello310.json"


def sources():
    names = [
        "Protocolo.md",
        "Decision.md",
        "entorno.sh",
        "preparar.sh",
        "generar.sh",
        "banco311.py",
        "preparar311.py",
        "trayectoria306.py",
        "mecanica307.py",
        "residuo307.py",
        "senales308.py",
        "train306.py",
        "regla309.py",
        "Desarrollo309.json",
        "lector310.py",
        "archivo311.py",
        "evaluar311.py",
        "sello310.py",
        "nube/preparar307.py",
        "nube/entrenar306.py",
        "nube/matrices.json",
        "../Ciclos300/Sello304.json",
        "../Ciclos300/Tomas305.csv",
        "../Ciclos282/metricas287.py",
    ]
    names.extend(
        f"nube/pesos/color{i}.{ext}" for i in range(8) for ext in ("npz", "json")
    )
    return {k: hashlib.sha256((ROOT / k).read_bytes()).hexdigest() for k in names}


def verify():
    sello304.verify()
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("La versión no coincide con la registrada en 310")


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=2)
            f.write("\n")
    verify()
    print("Cadena de sellos hasta 310 verificada")

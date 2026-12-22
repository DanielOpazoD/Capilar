"""Comprobación de integridad de la política de publicación."""

import hashlib
import json
import sys
from pathlib import Path

import sello286

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello292.json"


def sources():
    files = (
        "Protocolo.md Decision.md entorno.sh espacio288.py ajuste289.py persistencia290.py "
        "regla291.py Desarrollo291.json falange.npz halo.npz lector292.py sello292.py "
        "banco293.py preparar293.py generar.sh preparar.sh luz293.py ../Ciclos282/Sello.json"
    )
    return {
        f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in files.split()
    }


def verify():
    sello286.verify()
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Sello 292 inválido")


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sellos 286 y 292 verificados")

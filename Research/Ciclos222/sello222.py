"""Guardar y verificar el estado previo al examen."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello222.json"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sources():
    names = "rutas222.py anatomia222.py prueba222.py Retirada.md Desarrollo222.json sello222.py".split()
    return {k: digest(ROOT / k) for k in names}


def verify():
    if json.loads(TARGET.read_text()) != sources():
        raise ValueError("El lector o el examen cambiaron")
    if (ROOT.parent / "Ciclos216").exists():
        from sello220 import verify as previous

        previous()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello verificado", digest(TARGET))

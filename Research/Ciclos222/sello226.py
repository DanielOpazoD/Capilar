"""Guardar y verificar el estado previo al examen."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sources():
    names = """Sello222.json sello226.py Protocolo.md nube/entrenar223.py train223.py inferir223.py
    preparar225.py referencias225.py optica225.py ajustar226.py tiempo226.py lector226.py transferencia226.py
    evaluar227.py metricas227.py comparar227.py releer227.py Politica226.json Desarrollo226.json""".split()
    names.extend(f"nube/pesos/{i}.npz" for i in range(8))
    return {k: digest(ROOT / k) for k in names}


def verify():
    if json.loads(TARGET.read_text()) != sources():
        raise ValueError("El lector o el examen cambiaron")
    if (ROOT / "sello222.py").exists():
        from sello222 import verify as previous

        previous()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello verificado", digest(TARGET))

"""Cierre de las reglas de admisión y auditoría."""

from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def sources():
    files = """bases.py train201.py hazard200.py preparar200.py ajustar202.py fusion202.py
    inferir201.py lector202.py previo203.py extra203.py transferencia203.py registro/causal198.py
    evaluar203.py releer203.py comparar203.py sello202.py Politica.json Desarrollo.json
    Hazard.npz Hazard.json Causal.json Protocolo.md""".split()
    files.extend([f"nube/pesos/{i}.npz" for i in range(8)])
    return {p: digest(ROOT / p) for p in files}


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Cambió el lector o la evaluación")
    if (ROOT.parent / "Ciclos192").exists():
        from sello196 import verify as prior

        prior()


if __name__ == "__main__":
    import sys

    if "--cerrar" in sys.argv:
        data = sources()
        with TARGET.open("x") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
    verify()
    print("Sello 202 correcto", digest(TARGET))

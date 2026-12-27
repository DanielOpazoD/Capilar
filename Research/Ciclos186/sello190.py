"""Cierre de las reglas de admisión y auditoría."""

from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def sources():
    files = [
        "datos186.py",
        "train189.py",
        "inferir189.py",
        "integrar190.py",
        "ajustar190.py",
        "preparar191.py",
        "lector190.py",
        "comparar191.py",
        "evaluar191.py",
        "releer191.py",
        "ventanas/extraer188.py",
        "sello190.py",
        "Politica.json",
        "Desarrollo.json",
        "Protocolo.md",
        "Banco189.json",
    ]
    files.extend([f"nube/pesos/{i}.npz" for i in range(8)])
    return {p: digest(ROOT / p) for p in files}


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Cambió el lector o la evaluación")
    if (ROOT.parent / "Ciclos180").exists():
        from sello184 import verify as prior

        prior()


if __name__ == "__main__":
    import sys

    if "--cerrar" in sys.argv:
        data = sources()
        with TARGET.open("x") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
    verify()
    print("Sello 190 correcto", digest(TARGET))

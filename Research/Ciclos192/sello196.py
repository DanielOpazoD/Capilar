"""Cierre de las reglas de admisión y auditoría."""

from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def sources():
    files = [
        "datos192.py",
        "train195.py",
        "curvas194.py",
        "ajustar196.py",
        "fusion196.py",
        "inferir195.py",
        "lector196.py",
        "preparar197.py",
        "preparar_extra.py",
        "evaluar197.py",
        "releer197.py",
        "comparar197.py",
        "sello196.py",
        "Politica.json",
        "Desarrollo.json",
        "Banco195.json",
        "Protocolo.md",
    ]
    files.extend([f"nube/pesos/{i}.npz" for i in range(8)])
    return {p: digest(ROOT / p) for p in files}


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Cambió el lector o la evaluación")
    if (ROOT.parent / "Ciclos186").exists():
        from sello190 import verify as prior

        prior()


if __name__ == "__main__":
    import sys

    if "--cerrar" in sys.argv:
        data = sources()
        with TARGET.open("x") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
    verify()
    print("Sello 196 correcto", digest(TARGET))

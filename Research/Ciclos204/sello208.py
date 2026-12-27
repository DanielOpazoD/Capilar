"""Cierre de las reglas de admisión y auditoría."""

from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def sources():
    files = """rutas204.py datos204.py incertidumbre204.py rasgos205.py train207.py ajustar208.py fusion208.py
    inferir207.py lector208.py previo209.py evaluar209.py releer209.py comparar209.py sello208.py
    Politica.json Desarrollo.json Banco207.json Protocolo.md""".split()
    files.extend([f"nube/pesos/{i}.npz" for i in range(8)])
    return {p: digest(ROOT / p) for p in files}


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Cambió el lector o la evaluación")
    if (ROOT.parent / "Ciclos198").exists():
        from sello202 import verify as prior

        prior()


if __name__ == "__main__":
    import sys

    if "--cerrar" in sys.argv:
        data = sources()
        with TARGET.open("x") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
    verify()
    print("Sello 208 correcto", digest(TARGET))

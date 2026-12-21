"""Cierre de las reglas de admisión y auditoría."""

from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def sources():
    files = """rutas210.py registrar211.py secuencia211.py confirmar211.py temporal215.py
    train213.py inferir213.py ajustar214.py correccion214.py fusion214.py lector214.py
    previo215.py evaluar215.py comparar215.py releer215.py sello214.py
    Politica.json Desarrollo.json Confirmacion.json Secuencia.npz Secuencia.json Protocolo.md""".split()
    files.extend([f"nube/pesos/{i}.npz" for i in range(8)])
    return {p: digest(ROOT / p) for p in files}


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Cambió el lector o la evaluación")
    if (ROOT.parent / "Ciclos204").exists():
        from sello208 import verify as prior

        prior()


if __name__ == "__main__":
    import sys

    if "--cerrar" in sys.argv:
        data = sources()
        with TARGET.open("x") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
    verify()
    print("Sello 214 correcto", digest(TARGET))

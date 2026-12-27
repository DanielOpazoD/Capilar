"""Sellar reglas, código, pesos y criterios por contenido sin requerir el banco de videos."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = """Protocolo.md entorno.sh rutas258.py datos259.py regiones259.py
    Regiones259.npz Eje260.npz proyeccion260.py cambio260.py reloj260.py Reloj260.npz
    riesgo261.py Riesgo261.json regla262.py Regla262.json calibrar262.py Desarrollo262.json lector262.py
    preparar263.py evaluar263.py comparar263.py metricas263.py releer263.py sello262.py
    train258.py inferir258.py nube/entrenar258.py""".split()
    return {
        p: digest(ROOT / p) for p in files + [f"nube/pesos/{i}.npz" for i in range(8)]
    }


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Sello del modelo distinto")
    if (ROOT.parent / "Ciclos252").exists():
        from sello256 import verify as previous

        previous()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello 262 verificado", digest(TARGET))

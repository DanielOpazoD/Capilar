"""Verificar el lector y las reglas de evaluación antes y después de cada banco."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sources():
    names = """Protocolo.md sello238.py rutas234.py persistencia234.py preparar239.py caracteristicas237.py desarrollo.py
    aprendizaje237.py calibrar238.py regla238.py lector238.py evaluar239.py metricas239.py comparar239.py releer239.py
    train236.py inferir236.py nube/entrenar236.py Modelo237.json Bosque237.npz Regla238.json Desarrollo238.json""".split()
    names.extend(f"nube/pesos/{i}.npz" for i in range(8))
    return {k: digest(ROOT / k) for k in names}


def verify():
    if json.loads(TARGET.read_text()) != sources():
        raise ValueError("Cambió el lector o el examen")
    if (ROOT.parent / "Ciclos228").exists():
        from sello232 import verify as prior

        prior()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello verificado", digest(TARGET))

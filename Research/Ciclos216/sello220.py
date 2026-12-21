"""Guardar y verificar el estado previo al examen."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sources():
    names = """rutas216.py nube/entrenar216.py train216.py inferir216.py preparar217.py rescate217.py
    movimiento220.py prefijos219.py cierres219.py lector220.py evaluar221.py progresivo221.py comparar221.py
    metricas221.py releer221.py sello220.py Regla217.json Desarrollo217.json Cierres219.json Protocolo.md""".split()
    names.extend(f"nube/pesos/{i}.npz" for i in range(8))
    return {k: digest(ROOT / k) for k in names}


def verify():
    if json.loads(TARGET.read_text()) != sources():
        raise ValueError("El lector o el examen cambiaron")
    if (ROOT.parent / "Ciclos210").exists():
        from sello214 import verify as previous

        previous()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello verificado", digest(TARGET))

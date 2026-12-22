"""Sellar reglas, código, pesos y criterios por contenido sin requerir el banco de videos."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = """Protocolo.md entorno.sh rutas240.py datos240.py verde240.py robustez241.py
    train242.py inferir242.py nube/entrenar242.py meseta243.py regla244.py calibrar244.py
    lector244.py preparar245.py evaluar245.py metricas245.py comparar245.py releer245.py
    Calibracion243.json Regla244.json Desarrollo244.json sello244.py""".split()
    return {
        p: digest(ROOT / p) for p in files + [f"nube/pesos/{i}.npz" for i in range(8)]
    }


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Sello del modelo distinto")
    if (ROOT.parent / "Ciclos234").exists():
        from sello238 import verify as previous

        previous()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello 244 verificado", digest(TARGET))

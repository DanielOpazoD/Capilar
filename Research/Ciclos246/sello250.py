"""Sellar reglas, código, pesos y criterios por contenido sin requerir el banco de videos."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = """Protocolo.md entorno.sh rutas246.py color247.py contraste248.py coherencia249.py
    reloj250.py regla250.py calibrar250.py lector250.py train250.py inferir250.py nube/entrenar250.py
    preparar251.py evaluar251.py comparar251.py metricas251.py releer251.py confirmar251.py
    Color247.json Modelo249.json Bosque250.npz Regla250.json Desarrollo250.json sello250.py""".split()
    return {
        p: digest(ROOT / p) for p in files + [f"nube/pesos/{i}.npz" for i in range(8)]
    }


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Sello del modelo distinto")
    if (ROOT.parent / "Ciclos240").exists():
        from sello244 import verify as previous

        previous()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello 250 verificado", digest(TARGET))

"""Sellar reglas, código, pesos y criterios por contenido sin requerir el banco de videos."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = """Protocolo.md entorno.sh rutas270.py desarrollo274.py reticula270.py
    observacion274.py Optica274.npz alternativas274.py Biblioteca274.npz evidencia274.py reloj274.py Reloj274.npz
    regla274.py Regla274.json calibrar274.py Desarrollo274.json lector274.py preparar275.py perfil270.py
    evaluar275.py comparar275.py metricas275.py releer275.py auditoria275.py contraste275.py sello274.py
    train270.py inferir270.py nube/entrenar270.py""".split()
    return {
        p: digest(ROOT / p) for p in files + [f"nube/pesos/{i}.npz" for i in range(8)]
    }


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Sello del modelo distinto")
    if (ROOT.parent / "Ciclos264").exists():
        from sello268 import verify as previous

        previous()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello 274 verificado", digest(TARGET))

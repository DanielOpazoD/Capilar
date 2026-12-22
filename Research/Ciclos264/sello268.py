"""Sellar reglas, código, pesos y criterios por contenido sin requerir el banco de videos."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = """Protocolo.md entorno.sh rutas264.py acuerdo264.py desarrollo264.py reticula264.py
    zonas266.py Optica266.npz cola266.py Cola266.json evidencia268.py reloj268.py Reloj268.npz
    regla268.py Regla268.json calibrar268.py Desarrollo268.json lector268.py preparar269.py
    evaluar269.py comparar269.py metricas269.py releer269.py auditoria269.py sello268.py
    train265.py inferir265.py nube/entrenar265.py""".split()
    return {
        p: digest(ROOT / p) for p in files + [f"nube/pesos/{i}.npz" for i in range(8)]
    }


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Sello del modelo distinto")
    if (ROOT.parent / "Ciclos258").exists():
        from sello262 import verify as previous

        previous()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello 268 verificado", digest(TARGET))

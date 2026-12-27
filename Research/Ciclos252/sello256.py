"""Sellar reglas, código, pesos y criterios por contenido sin requerir el banco de videos."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = """Protocolo.md entorno.sh rutas252.py gemelos253.py contrafactual254.py
    limite255.py espacial255.py trasplante255.py reloj255.py regla256.py calibrar256.py
    Modelo254.npz Reloj255.npz Regla256.json Desarrollo256.json lector256.py estado.py
    preparar257.py evaluar257.py comparar257.py metricas257.py releer257.py sello256.py
    train252.py inferir252.py nube/entrenar252.py""".split()
    return {
        p: digest(ROOT / p) for p in files + [f"nube/pesos/{i}.npz" for i in range(8)]
    }


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Sello del modelo distinto")
    if (ROOT.parent / "Ciclos246").exists():
        from sello250 import verify as previous

        previous()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello 256 verificado", digest(TARGET))

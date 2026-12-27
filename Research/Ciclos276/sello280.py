"""Sellar reglas, código, pesos y criterios por contenido sin requerir el banco de videos."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = """Protocolo.md entorno.sh rutas276.py reticula276.py campo277.py optica278.py deriva278.py
    curvaRobusta278.npz planaRobusta278.npz hipotesis279.py reloj279.py Reloj279.npz evidencia279.py desarrollo279.py
    regla280.py Regla280.json calibrar280.py Desarrollo280.json lector280.py preparar281.py perfil276.py
    evaluar281.py comparar281.py metricas281.py releer281.py auditoria281.py contraste281.py sello280.py
    train276.py inferir276.py nube/entrenar276.py""".split()
    return {
        p: digest(ROOT / p) for p in files + [f"nube/pesos/{i}.npz" for i in range(8)]
    }


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Sello del modelo distinto")
    if (ROOT.parent / "Ciclos270").exists():
        from sello274 import verify as previous

        previous()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello 280 verificado", digest(TARGET))

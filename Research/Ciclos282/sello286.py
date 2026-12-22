"""Identificar por contenido la política y el protocolo antes de evaluar."""

from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sources():
    files = """Protocolo.md Decision.md entorno.sh rutas282.py reticula282.py
    train282.py inferir282.py perfil282.py sesgo283.py reconstruir284.py regla285.py
    desarrollo285.py calibrar285.py Nivel283.npz Retro284.npz Desarrollo285.json Regla285.json Intervalos285.json
    lector286.py preparar287.py evaluar287.py comparar287.py metricas287.py auditoria287.py releer287.py
    sello286.py deriva287.py""".split()
    return {
        f: digest(ROOT / f) for f in files + [f"nube/pesos/{j}.npz" for j in range(8)]
    }


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("Sello 286 inválido")
    if (ROOT.parent / "Ciclos276").exists():
        from sello280 import verify as old

        old()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello 286 verificado", digest(TARGET))

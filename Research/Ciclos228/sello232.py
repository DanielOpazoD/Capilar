"""Guardar y verificar el estado previo al examen."""

import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sources():
    names = """Sello228.json sello232.py Protocolo.md nube/entrenar229.py train229.py inferir229.py
    ruido231.py Ruido.json senal231.py bosque231.py preparar231.py ajustar232.py regla232.py lector232.py
    evaluar233.py metricas233.py comparar233.py releer233.py Modelo231.json Bosque231.npz Regla232.json Desarrollo232.json""".split()
    names.extend(f"nube/pesos/{i}.npz" for i in range(8))
    return {k: digest(ROOT / k) for k in names}


def verify():
    if json.loads(TARGET.read_text()) != sources():
        raise ValueError("El lector o el examen cambiaron")
    from sello228 import verify as anatomy

    anatomy()
    if (ROOT.parent / "Ciclos222").exists():
        from sello226 import verify as previous

        previous()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        with TARGET.open("x") as f:
            json.dump(sources(), f, indent=1)
            f.write("\n")
    verify()
    print("Sello verificado", digest(TARGET))

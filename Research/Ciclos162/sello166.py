"""Fijar el protocolo, pesos, algoritmos y puntos de corte antes de predecir."""

from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "r167/Sello.json"


def digest():
    paths = """Protocolo.md anatomia163.py explorar163.py bancos162.py campo162.py historial165.py elegir165.py evidencia165.py inferir164.py pesos164.py reloj165.py lector166.py ejecutar167.py verificar167.py sello166.py auditoria/medir.py r164/Banco.json r164/Entrenamiento.json r164/entrenar164.py r164/red164.py r165/Politica.json simulador/sets162.py codec162.py extra162.py contraste167.py estres166.py r165/Dependencias.json pares166.py""".split()
    paths.extend(f"r164/pesos/color{i}.npz" for i in range(12))
    return {s: hashlib.sha256((ROOT / s).read_bytes()).hexdigest() for s in paths}


def check():
    if json.loads(DEST.read_text()) != digest():
        raise ValueError("Cambió el lector sellado")


if __name__ == "__main__":
    if "--sellar" in sys.argv:
        if any(DEST.parent.glob("Lecturas*")) or any(DEST.parent.glob("Confirmacion*")):
            raise ValueError("Ya se abrió el examen")
        with DEST.open("x") as f:
            json.dump(digest(), f, indent=1)
    check()

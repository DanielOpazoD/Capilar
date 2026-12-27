"""Fijar el protocolo, pesos, algoritmos y puntos de corte antes de predecir."""

from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "r149/Sello.json"


def digest():
    paths = """Protocolo.md bancos144.py campo144.py referencias144.py confirmar147.py elegir147.py inferir146.py pesos146.py reloj147.py lector148.py ejecutar149.py verificar149.py sello148.py auditoria/medir.py r146/Banco.json r146/Entrenamiento.json r146/entrenar146.py r146/red146.py r147/Politica.json simulador/sets144.py""".split()
    paths.extend(f"r146/pesos/color{i}.npz" for i in range(12))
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

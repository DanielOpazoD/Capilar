"""Fijar el protocolo, pesos, algoritmos y puntos de corte antes de predecir."""

from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "r161/Sello.json"


def digest():
    paths = """Protocolo.md bancos156.py campo156.py atlas158.py fijo158.py confirmar159.py elegir159.py inferir157.py pesos157.py reloj159.py lector160.py ejecutar161.py verificar161.py sello160.py auditoria/medir.py r157/Banco.json r157/Entrenamiento.json r157/entrenar157.py r157/red157.py r159/Politica.json simulador/sets156.py codec156.py extra156.py contraste161.py estres160.py pares158.py r159/Dependencias.json""".split()
    paths.extend(f"r157/pesos/color{i}.npz" for i in range(12))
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

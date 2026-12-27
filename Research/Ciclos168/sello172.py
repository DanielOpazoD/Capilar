"""Fijar el protocolo, pesos, algoritmos y puntos de corte antes de predecir."""

from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "r173/Sello.json"


def digest():
    paths = """Protocolo.md bancos168.py campo168.py explorar168.py dominios168.py codec168.py extra168.py
    reconstruir168.py confiar169.py inferir170.py pesos170.py reloj171.py elegir171.py lector172.py
    sello172.py ejecutar173.py verificar173.py estres172.py simulador/sets168.py r168/Historico.json
    r170/Banco.json r170/Entrenamiento.json r170/red170.py r170/entrenar170.py r171/Politica.json
    auditoria/medir.py intervencion168.py""".split()
    paths.extend(f"r170/pesos/color{i}.npz" for i in range(12))
    return {s: hashlib.sha256((ROOT / s).read_bytes()).hexdigest() for s in paths}


def check():
    if json.loads(DEST.read_text()) != digest():
        raise ValueError("Cambió el lector sellado")


if __name__ == "__main__":
    if "--sellar" in sys.argv:
        if (
            any(DEST.parent.glob("Inicio*"))
            or any(DEST.parent.glob("Lecturas*"))
            or any(DEST.parent.glob("Confirmacion*"))
        ):
            raise ValueError("Ya se abrió el examen")
        with DEST.open("x") as f:
            json.dump(digest(), f, indent=1)
    check()

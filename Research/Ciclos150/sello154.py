"""Fijar el protocolo, pesos, algoritmos y puntos de corte antes de predecir."""

from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "r155/Sello.json"


def digest():
    paths = """Protocolo.md r153/Enmienda.md bancos150.py campo150.py confirmar153.py elegir153.py inferir152.py pesos152.py reloj153.py lector154.py ejecutar155.py verificar155.py sello154.py auditoria/medir.py r152/Banco.json r152/Entrenamiento.json r152/entrenar152.py r152/red152.py r153/Politica.json simulador/sets150.py codec150.py extra150.py estres154.py contraste155.py parejas150.py optica155.py fijo150.py ausencias154.py r153/Dependencias.json""".split()
    paths.extend(f"r152/pesos/color{i}.npz" for i in range(12))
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

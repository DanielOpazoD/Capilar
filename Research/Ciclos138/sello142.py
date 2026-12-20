"""Fijar el protocolo, las redes, las pruebas y la política en un único manifiesto."""

from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "r143/Sello.json"


def digest():
    paths = """Protocolo.md bancos138.py campo138.py confirmar139.py desarrollo139.py elegir141.py inferir140.py pesos140.py proyeccion138.py reloj141.py lector142.py ejecutar143.py verificar143.py pruebas143.py repetir143.py comprobar_relectura.py sello142.py pronostico143.py intercambio143.py auditoria/medir.py r140/Banco.json r140/Entrenamiento.json r140/entrenar140.py r140/red140.py r141/Politica.json simulador/sets138.py reto/Intervalo.md""".split()
    paths.extend(f"r140/pesos/color{i}.npz" for i in range(12))
    return {s: hashlib.sha256((ROOT / s).read_bytes()).hexdigest() for s in paths}


def check():
    if json.loads(DEST.read_text()) != digest():
        raise ValueError("Cambió el lector sellado")


if __name__ == "__main__":
    if "--sellar" in sys.argv:
        if list(DEST.parent.glob("Lecturas*")) or list(
            DEST.parent.glob("Confirmacion*")
        ):
            raise ValueError("Ya se abrió el examen")
        with DEST.open("x") as f:
            json.dump(digest(), f, indent=1)
    check()

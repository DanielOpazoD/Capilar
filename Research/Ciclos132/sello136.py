"""Congelar programa, parámetros y composición de los tres bancos."""

from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent


def digest():
    paths = """Protocolo.md bancos132.py campo132.py cola132.py r134/Banco.json r134/Entrenamiento.json r134/red134.py r134/entrenar134.py pesos134.py inferir134.py elegir135.py rasgos133.py motores133.py confianza135.py arbol133.py grupos133.py puerta135.py r133/Politica.json r135/Politica.json lector136.py verificar137.py ejecutar137.py pronostico134.py auditoria/medir.py simulador/sets132.py reto/Intervalo.md sello136.py""".split()
    paths.extend(f"r134/pesos/color{i}.npz" for i in range(12))
    return {s: hashlib.sha256((ROOT / s).read_bytes()).hexdigest() for s in paths}


dest = ROOT / "r137/Sello.json"


def check():
    if json.loads(dest.read_text()) != digest():
        raise ValueError("Cambió el lector sellado")


if __name__ == "__main__":
    if "--sellar" in sys.argv:
        assert not list(dest.parent.glob("Lecturas*"))
        d = digest()
        with dest.open("x") as f:
            json.dump(d, f, indent=1)
    check()

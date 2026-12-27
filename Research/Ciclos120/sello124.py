"""Congelar programa, parámetros y composición de los tres bancos."""

from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent


def digest():
    paths = """Protocolo.md bancos120.py campo120.py residual120.py r122/Banco.json r122/Entrenamiento.json r122/red122.py r122/entrenar122.py pesos122.py inferir122.py r122/Bandas.json fusion123.py aprender123.py lector123.py elegir124.py r124/Politica.json lector124.py verificar125.py ejecutar125.py auditoria/medir.py incertidumbre122.py simulador/IntegridadGlobal.json sello124.py""".split()
    paths.extend(f"r122/pesos/color{i}.npz" for i in range(12))
    return {s: hashlib.sha256((ROOT / s).read_bytes()).hexdigest() for s in paths}


dest = ROOT / "r125/Sello.json"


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

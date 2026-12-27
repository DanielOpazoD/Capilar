"""Congelar programa, parámetros y composición de los tres bancos."""

from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent


def digest():
    paths = """Protocolo.md bancos126.py campo126.py r128/Banco.json r128/Entrenamiento.json r128/red128.py r128/entrenar128.py pesos128.py inferir128.py puerta127.py soporte129.py motor129.py aprender129.py factorial130.py r127/Testigo.json contraste131.py r130/Politica.json lector130.py verificar131.py ejecutar131.py auditoria/medir.py simulador/IntegridadGlobal.json sello130.py""".split()
    paths.extend(f"r128/pesos/color{i}.npz" for i in range(12))
    return {s: hashlib.sha256((ROOT / s).read_bytes()).hexdigest() for s in paths}


dest = ROOT / "r131/Sello.json"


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

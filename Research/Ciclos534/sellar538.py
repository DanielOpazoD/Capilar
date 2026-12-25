from hashlib import sha256
import json
from rutas538 import HERE


def manifest():
    names = "Plan538.md banco538.py rutas538.py sensor534.py malla535.py extraer536.py anterior536.py datos536.py train537.py inferir537.py diagnostico538.py optica538.py Arboles538.npz ablar538.py calibrar538.py decision538.py Desarrollo538.json lector538.py metricas538.py evaluar538.py nube/Nube.json nube/matrices.json nube/entrenar537.py".split()
    names.extend(
        f"nube/pesos/color{i}.{ext}" for i in range(16) for ext in ("json", "npz")
    )
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in names}


def verify():
    if manifest() != json.loads((HERE / "Sello538.json").read_text()):
        raise ValueError("Cambio posterior al sello")


if __name__ == "__main__":
    with (HERE / "Sello538.json").open("x") as f:
        json.dump(manifest(), f, indent=2)

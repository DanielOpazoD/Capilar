from hashlib import sha256
import json
from rutas532 import HERE


def manifest():
    files = "Plan532.md rutas532.py optica528.py tejido529.py extraer530.py banco532.py datos530.py train531.py inferir531.py cierre532.py perfil532.py Bosque532.npz politica532.py reposo532.py ampliar532.py evaluar532.py perturbaciones532.py Desarrollo532.json nube/matrices.json nube/entrenar531.py nube/Nube.json".split()
    files.extend(
        f"nube/pesos/color{i}.{suffix}" for i in range(16) for suffix in ["npz", "json"]
    )
    return {f: sha256((HERE / f).read_bytes()).hexdigest() for f in files}


def verify():
    if json.loads((HERE / "Sello532.json").read_text()) != manifest():
        raise ValueError("Archivos modificados")


if __name__ == "__main__":
    with (HERE / "Sello532.json").open("x") as f:
        json.dump(manifest(), f, indent=2)

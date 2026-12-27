"""Cerrar una vez los componentes del lector. Mantener separado del examen."""

import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "Sello.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    paths = [
        ROOT / f
        for f in (
            "Politica.json",
            "Desarrollo.json",
            "Protocolo.md",
            "datos174.py",
            "train174.py",
            "inferencia174.py",
            "fisica176.py",
            "optica176.npz",
            "decision177.py",
            "reloj178.py",
            "desarrollo178.py",
            "lector178.py",
            "contrastes178.py",
            "evaluar179.py",
            "metricas179.py",
            "sello178.py",
        )
    ]
    paths += [ROOT / "nube/pesos" / f"{i}.npz" for i in range(8)]
    if not all(p.is_file() for p in paths):
        raise ValueError("Faltan redes")
    return {str(k.relative_to(ROOT)): digest(k) for k in sorted(paths)}


def verify():
    if sources() != json.loads(TARGET.read_text()):
        raise ValueError("El lector ya no coincide con su sello")


if __name__ == "__main__":
    import sys

    if "--cerrar" in sys.argv:
        data = sources()
        with TARGET.open("x") as f:
            json.dump(data, f, indent=1)
            f.write("\n")
    verify()
    print("Sello verificado", digest(TARGET))

"""Lista inmutable del lector y de las reglas de examen."""

from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent
seal = ROOT / "Sello.json"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def keys():
    files = [
        "datos180.py",
        "atlas181.py",
        "mascara181.py",
        "train183.py",
        "inferir183.py",
        "evidencia182.py",
        "reloj180.py",
        "lectura184.py",
        "ajustar184.py",
        "Politica.json",
        "Desarrollo.json",
        "sello184.py",
        "evaluar185.py",
        "comparar185.py",
        "parejas185.py",
        "preparar_pares.py",
        "Protocolo.md",
    ]
    files += [f"nube/pesos/{j}.npz" for j in range(8)]
    return {f: digest(ROOT / f) for f in files}


def verify():
    if keys() != json.loads(seal.read_text()):
        raise ValueError("Lector 184 no coincide con el cierre")
    previous = ROOT.parent / "Ciclos174"
    if previous.exists():
        from sello178 import verify as older

        older()


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        data = keys()
        with seal.open("x") as f:
            json.dump(data, f, indent=1)
            f.write("\n")
    verify()
    print("Cierre 184 verificado", digest(seal))

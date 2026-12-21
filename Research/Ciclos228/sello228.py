from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def verify():
    names = "sello228.py anatomia228.py estudio228.py localizacion228.py rutas228.py Piloto228.json".split()
    current = {k: digest(ROOT / k) for k in names}
    file = ROOT / "Sello228.json"
    if __name__ == "__main__" and "--cerrar" in sys.argv:
        with file.open("x") as f:
            json.dump(current, f, indent=1)
    if current != json.loads(file.read_text()):
        raise ValueError("Cambió el localizador")
    if (ROOT.parent / "Ciclos222").exists():
        from sello222 import verify as previous

        previous()


if __name__ == "__main__":
    verify()

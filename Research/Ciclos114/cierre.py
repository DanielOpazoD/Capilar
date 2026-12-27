"""Cerrar la política antes de calcular las predicciones de las nuevas manos."""

import json, hashlib, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "r119/Sello.json"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def digest():
    files = [
        "Protocolo.md",
        "politica.py",
        "r114/cruce.py",
        "r115/calidad.py",
        "r116/red116.py",
        "r116/entrenar116.py",
        "r116/Entrenamiento.json",
        "r116/Banco.json",
        "r117/Politica.json",
        "r117/riesgo.py",
        "motor114.py",
        "datos114.py",
        "campo114.py",
        "historial.py",
        "redlocal.py",
        "evaluar.py",
        "verificar.py",
        "auditoria/medir.py",
        "aprender.py",
        "lector114.py",
    ]
    paths = [ROOT / p for p in files] + sorted((ROOT / "r116/pesos").glob("*.npz"))
    return {str(p.relative_to(ROOT)): sha(p) for p in paths}


def check():
    if json.loads(DEST.read_text()) != digest():
        raise ValueError("El lector difiere del cierre")


if __name__ == "__main__":
    if "--sellar" in sys.argv:
        assert len(list((ROOT / "r116/pesos").glob("*.npz"))) == 12
        assert not list(DEST.parent.glob("Lecturas*.json"))
        with DEST.open("x") as f:
            json.dump(digest(), f, indent=1)
    check()

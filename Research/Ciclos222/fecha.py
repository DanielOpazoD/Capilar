"""Ejecutar el experimento de fecha sobre un video sin afectar al lector base."""

import argparse
from pathlib import Path
from lector226 import analyze, display
from respaldo226 import bounded
from adicional import digest
from rutas222 import ROOT, read

if __name__ == "__main__":
    for k, v in read(ROOT / "SelloAdicional.json").items():
        if digest(ROOT / k) != v:
            raise ValueError("Cambió el ensayo de fechas")
    p = argparse.ArgumentParser()
    p.add_argument("archivo", type=Path)
    args = p.parse_args()
    try:
        r = analyze(args.archivo)
    except ValueError as err:
        p.exit(2, "Sin cifra · " + str(err) + "\n")
    r["fecha"] = bounded(r)
    print("Investigación · Decisión del 220 y revisión de fecha compartida")
    if not r["fecha"]:
        print("Sin cifra · " + r["route220"])
    else:
        print("Referencia 220 ·", display(r, "220"))
        print("Variante de fecha ·", display(r, "fecha"))

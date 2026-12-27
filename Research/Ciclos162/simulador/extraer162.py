"""Perfilar el banco nuevo por orden de disponibilidad. No se evalúan decisiones."""

from pathlib import Path
from unittest.mock import patch
import sys, time

import datos

CACHE = Path(__file__).resolve().parents[3] / "build/ciclos162"


def extract(k):
    folder = CACHE / k
    while not (folder / "ready.json").is_file():
        time.sleep(3)
    if (folder / "perfiles.npz").is_file():
        return
    for name, sha in datos.read(folder / "ready.json")["sha256"].items():
        assert datos.sha(folder / name) == sha
    if k in ("estres", "deriva"):
        ids = range(8000001, 8000097) if k == "estres" else range(7900001, 7900049)
        with patch.object(datos, "read", lambda f: {k: {"reto": ids}}):
            datos.baseline(k)
    else:
        datos.baseline(k)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("No ejecutar con -O")
    datos.CACHE = CACHE
    for k in sys.argv[1:]:
        extract(k)

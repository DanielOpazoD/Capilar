"""Lector exploratorio separado de la variante 238 fijada antes del examen."""

from pathlib import Path
import argparse
from consenso234 import consensus, digest, ROOT
from lector238 import analyze, FIXED, display
from rutas234 import read
from sello238 import verify


def agreement(path):
    from anatomia222 import c

    verify()
    for name, value in read(ROOT / "SelloExtra.json").items():
        p = ROOT / ("consenso234.py" if name == "concordancia.py" else name)
        if digest(p) != value:
            raise ValueError("Cambió la regla exploratoria")
    t, _ = c.atlas80.decode(path)
    if not len(t) or t[-1] < 9.9:
        return None, "duración insuficiente"
    trial = analyze(path)
    row = {k: trial.get(k) for k in ("220", "232", "238", *FIXED)}
    choice = consensus(row)
    if choice:
        return choice, "tiempo del 232" if row["232"] else "rescate del 238"
    reason = (
        "falta acuerdo entre plazos" if row["232"] or row["238"] else trial["route238"]
    )
    return None, reason


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Capilar · Contraste de tres plazos")
    parser.add_argument("video", type=Path)
    try:
        value, msg = agreement(parser.parse_args().video)
        print("Investigación · Concordancia temporal")
        print(display({"238": value, "route238": msg}))
        if value:
            print("Lectura retrospectiva · " + msg)
    except (ValueError, FileNotFoundError) as error:
        parser.exit(2, "Sin cifra · " + str(error) + "\n")

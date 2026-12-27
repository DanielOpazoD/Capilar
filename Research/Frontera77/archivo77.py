"""Preparación local, fuera de la nube. No reconstruir etiquetas de pares en inferencia."""

import sys
from pathlib import Path
from contextlib import nullcontext
from replica76 import register

register()
import archivo76
import evaluar76
import banco77
import json
import numpy as np

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build" / "r77"
PAST = archivo76.GROUPS
TEST = ("ciega77", "replica77")


def materialize(g):
    assert g in (*PAST, *TEST)
    folder = HOME / "datos"
    folder.mkdir(exist_ok=True)
    with nullcontext() if g in PAST else banco77.registrar(g):
        rows = evaluar76.evaluate(g)
        data = archivo76.sensors(g)
        assert sorted(r["index"] for r in rows if r["z"]) == list(range(len(data)))
        np.save(folder / (g + ".npy"), data.astype("e"))
        (folder / (g + ".json")).write_text(json.dumps(rows, allow_nan=False))
        print(g, len(rows), len(data), flush=True)


if __name__ == "__main__":
    from politica76 import verify

    verify()
    for g in sys.argv[1:] or PAST:
        materialize(g)

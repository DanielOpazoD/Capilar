"""Prueba externa al generador de señales. El extractor Swift procesa escenas RGB simuladas."""

import json

from generar612 import swift

from banco660 import WORK

START, COUNT, NAME = 114000, 96, "swift664"


def prepare():
    profiles = set(range(START, START + COUNT))
    for path in WORK.parent.glob("ciclos*/*/plan600.json"):
        if path.parent == WORK / NAME:
            continue
        prior = {r["grupo"] for r in json.loads(path.read_bytes())}
        if profiles & prior:
            raise ValueError("Perfil Swift ya utilizado")
    swift(NAME, START, COUNT, work=WORK)
    rows = json.loads((WORK / f"{NAME}.json").read_bytes())
    if len(rows) != 12 * COUNT + COUNT // 4 or {r["grupo"] for r in rows} != profiles:
        raise ValueError("Perfiles Swift inesperados")


if __name__ == "__main__":
    prepare()

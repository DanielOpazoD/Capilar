"""Transferencia adicional sobre 64 perfiles de Directa 570. Solo genera señales e inferencias."""

import json

from confirmar612 import CONFIRM
from generar612 import BANKS as FIRST
from generar612 import swift

from banco618 import BANKS, WORK, baseline

NAME = "swift619"
START, COUNT = 71000, 64
PLAN = {NAME: (START, COUNT, "swift")}


def main():
    fresh = set(range(START, START + COUNT))
    # Los perfiles hasta el ensayo 607 se encuentran dentro de 60000–62499.
    reserved = set(range(60000, 62500))
    for series in (FIRST, CONFIRM, BANKS):
        for start, count, kind in series.values():
            if kind == "swift":
                reserved.update(range(start, start + count))
    if fresh & reserved:
        raise ValueError("Perfil repetido en una serie previa")
    WORK.mkdir(parents=True, exist_ok=True)
    rows_file = WORK / f"{NAME}.json"
    if not rows_file.exists():
        swift(NAME, START, COUNT, work=WORK)
    rows = json.loads(rows_file.read_bytes())
    if len(rows) != COUNT * 12 + COUNT // 4 or {r["grupo"] for r in rows} != fresh:
        raise ValueError("Serie Swift incompleta o perfiles inesperados")
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Identificador repetido")
    baseline(NAME, rows, work=WORK, workers=2)
    from inferir616 import infer

    infer(NAME)


if __name__ == "__main__":
    main()

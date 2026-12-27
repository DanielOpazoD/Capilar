"""Transferencia adicional sobre perfiles de Directa 570. Solo genera señales e inferencias."""

import argparse
import json

from confirmar612 import CONFIRM
from generar612 import BANKS as FIRST
from generar612 import swift

from banco618 import BANKS, WORK, baseline

NAME = "swift619"
START, COUNT = 71000, 64
PLAN = {NAME: (START, COUNT, "swift")}
PLAN620 = {"swift620": (75000, 48, "swift")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ciclo", type=int, choices=(619, 620), default=619)
    ciclo = parser.parse_args().ciclo
    name = f"swift{ciclo}"
    start, count, _ = (PLAN620 if ciclo == 620 else PLAN)[name]
    fresh = set(range(start, start + count))
    # Los perfiles hasta el ensayo 607 se encuentran dentro de 60000–62499.
    reserved = set(range(60000, 62500))
    for series in (FIRST, CONFIRM, BANKS, PLAN, PLAN620):
        for key, (origin, size, kind) in series.items():
            if key != name and kind == "swift":
                reserved.update(range(origin, origin + size))
    if fresh & reserved:
        raise ValueError("Perfil repetido en otra serie")
    WORK.mkdir(parents=True, exist_ok=True)
    rows_file = WORK / f"{name}.json"
    if not rows_file.exists():
        swift(name, start, count, work=WORK)
    rows = json.loads(rows_file.read_bytes())
    if len(rows) != count * 12 + count // 4 or {r["grupo"] for r in rows} != fresh:
        raise ValueError("Serie Swift incompleta o perfiles inesperados")
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Identificador repetido")
    baseline(name, rows, work=WORK, workers=2)
    from inferir616 import infer

    infer(name)


if __name__ == "__main__":
    main()

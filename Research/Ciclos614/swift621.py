"""Confirmación independiente sobre 48 perfiles del extractor Swift de Directa 570."""

import json

from confirmar612 import CONFIRM
from generar612 import BANKS as FIRST
from generar612 import swift

from banco618 import BANKS, WORK, baseline
from swift619 import PLAN as PLAN619
from swift619 import PLAN620

NAME = "swift621"
START, COUNT = 77000, 48
PLAN = {NAME: (START, COUNT, "swift")}


def main():
    fresh = set(range(START, START + COUNT))
    reserved = set(range(60000, 62500))
    for series in (FIRST, CONFIRM, BANKS, PLAN619, PLAN620):
        for origin, size, kind in series.values():
            if kind == "swift":
                reserved.update(range(origin, origin + size))
    known_ids = set()
    for plan in WORK.parent.glob("ciclos*/*/plan600.json"):
        if plan.parent.name != NAME:
            for row in json.loads(plan.read_bytes()):
                reserved.add(row["grupo"])
                known_ids.add(row["id"])
    if fresh & reserved:
        raise ValueError("Perfil repetido en otra serie")
    WORK.mkdir(parents=True, exist_ok=True)
    path = WORK / f"{NAME}.json"
    if not path.exists():
        swift(NAME, START, COUNT, work=WORK)
    rows = json.loads(path.read_bytes())
    if len(rows) != COUNT * 12 + COUNT // 4 or {r["grupo"] for r in rows} != fresh:
        raise ValueError("Serie Swift incompleta o perfiles inesperados")
    ids = {r["id"] for r in rows}
    if len(ids) != len(rows) or ids & known_ids:
        raise ValueError("Identificador repetido")
    baseline(NAME, rows, work=WORK, workers=2)
    from inferir616 import infer

    infer(NAME)


if __name__ == "__main__":
    main()

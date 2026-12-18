"""Restituir las lecturas de cámara que versiones previas no habían almacenado."""

import json
import os
from concurrent.futures import ProcessPoolExecutor

from banco63 import pool_init
from perturbar72 import KINDS
from preparar73 import BANKS, NAMES, ROOT

from banco74 import HOME, TEST
from luces74 import work

BANKS["repite2"] = (ROOT / "repite2", NAMES)


def queries(group):
    folder = BANKS[group][0]
    dest = HOME / "luces" / group
    dest.mkdir(parents=True, exist_ok=True)
    for name in TEST:
        for i, r in enumerate(json.loads((folder / (name + ".json")).read_text())):
            if r["T"] is not None or i // 6 % 5:
                continue
            for mode in KINDS:
                file = mode + "-" + r["key"] + ".json"
                p = folder / "reto" / file
                if (
                    not json.loads(p.read_text())["trial"]
                    and not (dest / file).exists()
                ):
                    yield folder / name, r, mode, dest


if __name__ == "__main__":
    with ProcessPoolExecutor(
        int(os.getenv("WORKERS", "4")), initializer=pool_init
    ) as pool:
        for group in ("control", "inicial", "segunda", "examen", "repite", "repite2"):
            jobs = list(queries(group))
            print(group, len(jobs), flush=True)
            for i, _ in enumerate(pool.map(work, jobs)):
                if i % 128 == 127:
                    print(group, i + 1, flush=True)
            assert not list(queries(group))
            print(group, "listo", flush=True)

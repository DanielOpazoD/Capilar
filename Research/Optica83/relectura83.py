"""Releer por archivo todas las emisiones y una muestra de abstenciones."""

import json
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from banco83 import HERE, HOME
from lector83 import Lector83


@lru_cache
def reader():
    return Lector83()


def one(r):
    a = reader().analizar(HOME / r["arm"] / "clips" / (r["key"] + ".mp4"))
    missed = []
    gap = 0.0
    for k in ["base", "event", "online"]:
        if bool(r[k]) != bool(a[k]):
            missed.append(k)
        elif r[k]:
            gap = max(gap, max(abs(a[k][j] - r[k][j]) for j in ["onset", "t90", "at"]))
    return dict(key=r["key"], maxDifference=gap, changed=missed)


if __name__ == "__main__":
    selected = []
    seen = set()
    for name in ["Lecturas", "Reto", "Lentos"]:
        for r in json.loads((HERE / (name + ".json")).read_text()):
            key = r["arm"], r["slot"]
            if r["event"] or r["base"] or r["online"]:
                selected.append(r)
            elif key not in seen:
                selected.append(r)
                seen.add(key)
    print("Archivos", len(selected), flush=True)
    with ProcessPoolExecutor(5) as pool:
        data = list(pool.map(one, selected, chunksize=2))
    (HERE / "Relectura.json").write_text(json.dumps(data, indent=1))
    print(
        "Cambios",
        sum(bool(a["changed"]) for a in data),
        "máximo",
        max(a["maxDifference"] for a in data),
    )

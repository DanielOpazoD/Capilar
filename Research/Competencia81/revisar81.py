"""Relectura del MP4 sin usar los tensores de evaluación."""

import csv
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

from banco81 import HERE, HOME
from evaluar81 import save
from lector81 import Lector81


@lru_cache
def reader():
    return Lector81()


def check(r):
    row = reader().analizar(HOME / r["group"] / "clips" / (r["key"] + ".mp4"))
    delta = 0.0
    for k, out in [("80C", row["base"]), ("81", row["event"])]:
        assert bool(out) == bool(r[k + "_seconds"]), r["key"]
        if out:
            delta = max(
                delta,
                *(
                    abs(out[s] - float(r[k + "_" + j]))
                    for s, j in [("t90", "seconds"), ("at", "at")]
                ),
            )
        assert delta <= 1 / 30, r["key"]
    return dict(key=r["key"], maxDifference=delta)


if __name__ == "__main__":
    groups = set()
    selected = []
    for r in csv.DictReader((HERE / "Comparacion.csv").open()):
        if not r["81_seconds"] and not r["80C_seconds"]:
            if r["group"] in groups:
                continue
            groups.add(r["group"])
        selected.append(r)
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(check, selected))
    save("Relectura.json", results)
    print(len(results), max(r["maxDifference"] for r in results))

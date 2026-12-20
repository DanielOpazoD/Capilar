"""Releer en local toda emisión de la confirmación y una muestra de silencios."""

from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from campo102 import CACHE, ROOT, read, write
from lector102 import Reader
import sys


@lru_cache
def reader():
    return Reader(read(ROOT / "r107/Cierre.json")["champion"])


def check(r):
    a = reader().analyze(CACHE / "107" / r["arm"] / "clips" / (r["key"] + ".mp4"))
    changes = []
    gap = 0.0
    for key in ["origin", "anchor", "event"]:
        if bool(a[key]) != bool(r[key]):
            changes.append(key)
        elif a[key]:
            gap = max(gap, abs(a[key]["t90"] - r[key]["t90"]))
    return dict(key=r["key"], changes=changes, maxT90=gap)


if __name__ == "__main__":
    seen = set()
    selected = []
    for r in read(ROOT / "r107/Lecturas.json"):
        tag = r["arm"], r["slot"]
        if r["event"] or r["origin"] or r["anchor"]:
            selected.append(r)
        elif tag not in seen:
            selected.append(r)
            seen.add(tag)
    full = "--completa" in sys.argv
    if full:
        selected = read(ROOT / "r107/Lecturas.json")
    with ProcessPoolExecutor(8) as pool:
        results = list(pool.map(check, selected, chunksize=2))
    write(
        ROOT
        / ("r107/RelecturaCompleta.json" if full else "r107/RelecturaMuestra.json"),
        results,
    )
    print(
        len(results),
        sum(bool(r["changes"]) for r in results),
        max(r["maxT90"] for r in results),
    )

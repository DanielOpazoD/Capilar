"""Repetir desde MP4 individuales. La selección de muestra se fija antes del cierre."""

from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import sys
from lector124 import Reader
from bancos120 import ROOT, CACHE, write, read


@lru_cache
def reader():
    return Reader()


def repeat(r):
    a = reader().analyze(CACHE / "125" / r["arm"] / "clips" / (r["key"] + ".mp4"))
    different = [
        j for j in ["origin", "anchor", "prev", "event"] if bool(a[j]) != bool(r[j])
    ]
    delta = max(
        [
            abs(a[j]["t90"] - r[j]["t90"])
            for j in ["origin", "anchor", "prev", "event"]
            if a[j] and r[j]
        ]
        + [0.0]
    )
    return dict(key=r["key"], different=different, maxAbs=delta)


if __name__ == "__main__":
    rr = read(ROOT / "r125/Lecturas.json")
    full = "--todo" in sys.argv
    if not full:
        # Todas las altas y bajas, una escena de cada mano y cada falso.
        rr = [
            r
            for r in rr
            if bool(r["event"]) != bool(r["base"])
            or (r["event"] and r["T"] is None)
            or r["slot"] == r["seed"] % 10
        ]
    with ProcessPoolExecutor(10) as pool:
        results = []
        for n, row in enumerate(pool.map(repeat, rr, chunksize=2), 1):
            results.append(row)
            if n % 30 == 0:
                print(n, len(rr), flush=True)
    write(
        ROOT / "r125" / ("RelecturaTotal.json" if full else "Relectura.json"), results
    )
    if full:
        write(
            ROOT / "r125/Relectura.json",
            [
                z
                for r, z in zip(rr, results)
                if bool(r["event"]) != bool(r["base"])
                or (r["event"] and r["T"] is None)
                or r["slot"] == r["seed"] % 10
            ],
        )
    print(
        "Total",
        len(results),
        sum(bool(r["different"]) for r in results),
        max(r["maxAbs"] for r in results),
    )

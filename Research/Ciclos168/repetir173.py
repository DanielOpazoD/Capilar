"""Verificar todas las emisiones y una muestra prefijada de abstenciones."""

from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from bancos168 import ROOT, CACHE, write
from lector172 import Reader
from verificar173 import read, suffix


@lru_cache
def reader():
    return Reader()


def repeat(pair):
    bank, r = pair
    path = CACHE / bank / r["arm"] / "clips" / (r["key"] + ".mp4")
    z = reader().analyze(path)
    a, b = r["event"], z["event"]
    return dict(
        key=r["key"],
        bank=bank,
        emitted=bool(b),
        maxAbs=max(abs(a[k] - b[k]) for k in ("at", "onset", "t90"))
        if a and b
        else 0.0,
        same=bool(a) == bool(b),
        message=z["reason"],
    )


if __name__ == "__main__":
    jobs = [
        (k, r)
        for k, v in suffix.items()
        for r in read("Lecturas" + v + ".json")
        if r["event"]
        or r["prior166"]
        or r["prior160"]
        or r["prior154"]
        or r["idx"] is None
        or r["seed"] % 11 == r["slot"]
    ]
    with ProcessPoolExecutor(6) as pool:
        results = []
        for i, r in enumerate(pool.map(repeat, jobs, chunksize=2), 1):
            results.append(r)
            if i % 50 == 0:
                print(i, len(jobs), sum(not z["same"] for z in results), flush=True)
    write(ROOT / "r173/Relectura.json", results)
    assert all(z["same"] and z["maxAbs"] < 1e-4 for z in results)
    print(len(jobs), max(r["maxAbs"] for r in results))

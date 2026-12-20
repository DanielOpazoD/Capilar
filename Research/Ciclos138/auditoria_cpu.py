"""Relectura completa del lector congelado, con el mismo backend en ambas pasadas."""

import os

os.environ["DEVICE67"] = "cpu"
from concurrent.futures import ProcessPoolExecutor
from repetir143 import reader
from bancos138 import ROOT, CACHE, write
from verificar143 import read, suffix


def repeat(pair):
    bank, r = pair
    path = CACHE / bank / r["arm"] / "clips" / (r["key"] + ".mp4")
    out = reader().analyze(path)
    a, b = r["event"], out["event"]
    err = max(abs(a[k] - b[k]) for k in ("onset", "t90", "at")) if a and b else 0.0
    return dict(
        key=r["key"],
        bank=bank,
        emitted=bool(b),
        maxAbs=err,
        match=bool(a) == bool(b) and err < 1e-4,
        reason=out["reason"],
    )


if __name__ == "__main__":
    jobs = [(k, r) for k, v in suffix.items() for r in read("Lecturas" + v + ".json")]
    with ProcessPoolExecutor(10) as pool:
        results = []
        for i, r in enumerate(pool.map(repeat, jobs, chunksize=4), 1):
            results.append(r)
            if i % 160 == 0:
                print(i, sum(not q["match"] for q in results), flush=True)
    write(ROOT / "r143/ArchivosCPU.json", results)
    assert len(results) == 1920

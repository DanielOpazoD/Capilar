"""Comparar todos los vídeos y volver a construir la auditoría inicial."""

from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from local142 import Reader
from bancos138 import ROOT, CACHE, write
from verificar143 import read, suffix


@lru_cache
def engine():
    return Reader()


def repeat(pair):
    k, r = pair
    p = CACHE / k / r["arm"] / "clips" / (r["key"] + ".mp4")
    z = engine().analyze(p)
    a, b = r["event"], z["event"]
    return dict(
        key=r["key"],
        bank=k,
        emitted=bool(b),
        reason=z["reason"],
        different=["event"] if bool(a) != bool(b) else [],
        maxAbs=(
            max(abs(a[q] - b[q]) for q in ("t90", "at", "onset")) if a and b else 0.0
        ),
    )


if __name__ == "__main__":
    jobs = [(k, r) for k, v in suffix.items() for r in read("Lecturas" + v + ".json")]
    control = {r["key"] for r in read("RelecturaMixta.json")}
    jobs.sort(key=lambda v: v[1]["key"] not in control)
    results = []
    with ProcessPoolExecutor(9) as pool:
        for i, r in enumerate(pool.map(repeat, jobs, chunksize=3), 1):
            results.append(r)
            if i % 160 == 0 or i == len(control):
                print(
                    i,
                    sum(bool(z["different"]) for z in results),
                    max(z["maxAbs"] for z in results),
                    flush=True,
                )
            if i == len(control):
                write(ROOT / "r143/Relectura.json", results)
    write(ROOT / "r143/Individual.json", results)
    assert len(results) == 1920 and all(
        not q["different"] and q["maxAbs"] < 1e-4 for q in results
    )

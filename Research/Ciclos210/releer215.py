"""Relectura individual de tomas admitidas y rechazadas, con verificación desde MP4."""

from concurrent.futures import ProcessPoolExecutor
from rutas210 import T as W, ROOT, read, write
from lector214 import analyze
from sello214 import verify


def repeat(r):
    films = list((W / "banco" / r["bank"]).glob("*/clips/" + r["key"] + ".mp4"))
    assert len(films) == 1
    pred = analyze(films[0])
    delta = []
    for key in ("178", "182", "190", "196", "202", "208", "214"):
        assert bool(r[key]) == bool(pred[key]), (
            r["key"],
            r["route214"],
            pred["route214"],
            key,
        )
        if pred[key]:
            diff = abs(r[key]["t90"] - pred[key]["t90"])
            assert diff < 0.001
            delta.append(diff)
    return dict(key=r["key"], route=r["route214"], maxDelta=max(delta, default=0))


if __name__ == "__main__":
    verify()
    rows = read(ROOT / "Lecturas.json")
    subset = {}
    for name in ["173", "deriva", "estres"]:
        for flag in (False, True):
            for r in [r for r in rows if r["bank"] == name and bool(r["214"]) == flag][
                :5
            ]:
                subset[r["key"]] = r
    for r in rows:
        if r["route214"] in ("veto", "nueva"):
            subset[r["key"]] = r
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(repeat, subset.values()))
    print(len(results), max(r["maxDelta"] for r in results))
    write(ROOT / "Relectura.json", results)

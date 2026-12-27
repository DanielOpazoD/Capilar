"""Sensibilidad del banco de MP4 originales a omitir el resultado archivado."""

import csv, json
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2 as cv
import torch
from examen79 import save, report, verify
from lector79 import Lector79, HERE
from inferir78 import HOME, sha
from evaluar61 import score, stats


@lru_cache
def engine():
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    return Lector79()


def check(r):
    path = HOME / r["group"] / r["name"] / "clips" / (r["key"] + ".mp4")
    meta = json.loads((path.parents[1] / (r["seed"] + ".json")).read_text())
    assert next(m["sha"] for m in meta if m["key"] == r["key"]) == sha(path)
    row = engine().analizar(path)
    return r["key"], row["previous77"], row["event"]


def main():
    verify()
    rows = [
        r
        for f in ("Comparacion", "Replica")
        for r in csv.DictReader((HERE / (f + ".csv")).open())
        if r["name"] in ("examen", "replica")
    ]
    first = {}
    for g in ("replica78", "confirmacion79"):
        for n in ("examen", "replica"):
            data = json.loads((HOME / "series" / f"{g}-{n}.json").read_text())
            first.update({r["key"]: r["first"] for r in data})
    assert len(rows) == len(first) == 1800
    selected = [r for r in rows if first[r["key"]] or r["79_seconds"]]
    with ProcessPoolExecutor(5) as pool:
        single = {key: {"77C": a, "79": b} for key, a, b in pool.map(check, selected)}

    def result(raw, label, subset):
        def event(r):
            if raw and r["key"] in single:
                return single[r["key"]][label]
            if r[label + "_seconds"]:
                return dict(
                    t90=float(r[label + "_seconds"]), at=float(r[label + "_at"])
                )

        return stats([(r, score(r, event(r))) for r in subset])

    for r in rows:
        r["T"] = float(r["T"]) if r["T"] else None
        r["start"] = float(r["start"])
    out = dict(
        reread=len(single), archived=sum(bool(y) for y in first.values()), direct=single
    )
    for label, sub in [
        ("all", rows),
        ("slow", [r for r in rows if (r["T"] or 0) >= 6]),
    ]:
        out[label] = {
            method: {k: result(raw, k, sub) for k in ("77C", "79")}
            for method, raw in [("archive", False), ("without", True)]
        }
    save(
        "Directa.json",
        json.loads(json.dumps(out, default=lambda v: v.item(), allow_nan=False)),
    )
    print(out["all"], out["slow"])


if __name__ == "__main__":
    main()

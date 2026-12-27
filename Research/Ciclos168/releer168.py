"""Verificar todas las repeticiones de RGB declarando expresamente la procedencia."""

from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pares168 import load, TARGET
import json


@lru_cache
def reader():
    from lector172 import Reader

    return Reader()


def measure(r):
    src = TARGET.parents[2] / "build/ciclos168/codec/rgb0" / (r["key"] + ".mp4")
    a = reader().analyze(src, direct=True)["event"]
    b = r["event"]
    return dict(
        key=r["key"],
        accepted=bool(a),
        same=bool(a) == bool(b),
        error=max(abs(a[k] - b[k]) for k in ("t90", "onset", "at")) if a and b else 0.0,
    )


def verify():
    rr = load("Lecturasrgb0.json")
    got = load("RelecturaRGB.json")
    assert len(rr) == len(got) == 192
    for a, b in zip(rr, got, strict=True):
        assert (
            a["key"] == b["key"]
            and b["same"]
            and b["accepted"] == bool(a["event"])
            and 0.0 <= b["error"] < 0.0001
        )
    print(
        "Relectura RGB",
        len(rr),
        sum(r["accepted"] for r in got),
        max(r["error"] for r in got),
    )


if __name__ == "__main__":
    import sys

    if "--videos" in sys.argv:
        with ProcessPoolExecutor(4) as pool:
            rows = []
            for i, d in enumerate(
                pool.map(measure, load("Lecturasrgb0.json"), chunksize=2), 1
            ):
                rows.append(d)
                if i % 40 == 0:
                    print(i, sum(not r["same"] for r in rows), flush=True)
            (TARGET / "RelecturaRGB.json").write_text(
                json.dumps(rows, indent=1, allow_nan=False) + "\n"
            )
    verify()

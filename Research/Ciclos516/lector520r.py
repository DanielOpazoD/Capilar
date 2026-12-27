"""Variante prospectiva que requiere la vía regional incluso para aperturas de 514R."""

import argparse, json
from pathlib import Path
from lector520 import verify, interpret
from politica520 import classify


def read(signals, x):
    if x is None:
        return {"496": None, "520R": None, "why": "sin señal"}
    q = interpret(signals, x)
    out, why = classify(q, legacy=False)
    assert not q["496"] or q["496"] == out
    if out and not q["496"]:
        assert abs(out["at"] - q["origin"] - 9.9) < 1e-6
    return {"496": q["496"], "520R": out, "why": why}


if __name__ == "__main__":
    from video496 import extract

    p = argparse.ArgumentParser()
    p.add_argument("--video", required=True, type=Path)
    a = p.parse_args()
    verify()
    print(json.dumps(read(*extract(a.video)), ensure_ascii=False, allow_nan=False))

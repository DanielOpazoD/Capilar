"""Solo revisar abstenciones con el código 514 congelado."""

import argparse, json
from pathlib import Path
from lector514 import verify, interpret
from politica514 import classify


def read(signals, x):
    q = interpret(signals, x)
    if x is None:
        return {"496": None, "514R": None, "why": q["reason514"]}
    out, reason = classify(q, revision=False)
    assert not q["496"] or q["496"] == out
    if out and not q["496"]:
        assert abs(out["at"] - q["origin"] - 9.9) < 1e-6
    return {"496": q["496"], "514R": out, "why": reason}


if __name__ == "__main__":
    from video496 import extract

    parser = argparse.ArgumentParser(description="Réplica 514R de investigación")
    parser.add_argument("--video", type=Path, required=True)
    a = parser.parse_args()
    if not a.video.is_file():
        parser.error("Archivo ausente")
    verify()
    print(json.dumps(read(*extract(a.video)), ensure_ascii=False, allow_nan=False))

"""Copias de una misma mano nunca se usan entre sí para inferir."""

import json
import sys
from datos483 import WORK
from banco484 import GROUPS, ROOT, validate
from optica451 import predict


def extract(tag):
    import cv2 as cv

    cv.setNumThreads(1)
    out = {}
    for seed in GROUPS[tag]:
        for r in validate(seed):
            out[r["key"]] = predict(ROOT / "clips" / (r["key"] + ".mp4"))["score"]
    assert len(out) == 9 * len(GROUPS[tag])
    (WORK / f"optica484{tag}.json").write_text(json.dumps(out, allow_nan=False))
    print(tag, len(out))


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        extract(tag)

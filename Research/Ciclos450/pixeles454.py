"""Auditar qué queda de dos desenlaces tras guardar exactamente la misma fuente RGB."""

import json
import os
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

from banco454 import CRFS, GROUPS, ROOT, validate, verify_identity

HERE = Path(__file__).resolve().parent


def windows(row):
    import cv2 as cv

    v = cv.VideoCapture(
        str(ROOT / "clips" / (row["key"] + ".mp4")),
        cv.CAP_FFMPEG,
        [cv.CAP_PROP_N_THREADS, 1],
    )
    digest = sha256()
    try:
        assert v.isOpened() and abs(v.get(cv.CAP_PROP_FPS) - 30) < 1e-5
        for i in range(row["frames"]):
            ok, bgr = v.read()
            assert ok
            if not row["crf"]:
                digest.update(cv.cvtColor(bgr, cv.COLOR_BGR2RGB))
            yield bgr
        assert not v.read()[0]
        if not row["crf"]:
            assert digest.hexdigest() == row["feed"]
    finally:
        v.release()


def compare(seed):
    import cv2 as cv
    import numpy as np

    cv.setNumThreads(1)
    rows = validate(seed)
    tag = next(k for k, v in GROUPS.items() if seed in v)
    pairs = []
    for j, crf in enumerate(CRFS):
        x, y = rows[j], rows[3 + j]
        assert (
            x["case"] == "llega"
            and y["case"] == "detenida"
            and x["crf"] == y["crf"] == crf
        )
        assert x["start"] == y["start"]
        n = round(x["start"] * 30)
        cross = round(x["T"] * 30)
        first = None
        support = []
        for i, (a, b) in enumerate(zip(windows(x), windows(y), strict=True)):
            if first is None and not np.array_equal(a, b):
                first = i - n
            if n + cross <= i < n + cross + 15:
                difference = cv.absdiff(a, b)
                support.append(int((difference.max(axis=2) >= 2).sum()))
        assert len(support) == 15 and (first is None or first >= 0)
        assert x["sha"] != y["sha"] or first is None
        pairs.append(
            {
                "seed": seed,
                "tag": tag,
                "crf": crf,
                "key": x["key"],
                "control": y["key"],
                "neighbor": x["neighbor"],
                "T": x["T"],
                "limit": y["limit"],
                "firstFrame": first,
                "sameFile": x["sha"] == y["sha"],
                "support": support,
            }
        )
    return pairs


def summarize(pairs):
    return {
        "n": len(pairs),
        "sameFile": sum(x["sameFile"] for x in pairs),
        "sameMovie": sum(x["firstFrame"] is None for x in pairs),
        "throughT90": sum(
            x["firstFrame"] is None or x["firstFrame"] >= round(x["T"] * 30) + 1
            for x in pairs
        ),
        "throughHalf": sum(
            x["firstFrame"] is None or x["firstFrame"] >= round(x["T"] * 30) + 16
            for x in pairs
        ),
        "persistent": sum(sum(n >= 10 for n in x["support"]) >= 8 for x in pairs),
    }


def main():
    verify_identity()
    hands = [seed for group in GROUPS.values() for seed in group]
    meta = [(ROOT / "meta" / f"{s}.json").read_bytes() for s in hands]
    movies = [r for group in meta for r in json.loads(group)]
    assert len(movies) == 576 and len({r["feed"] for r in movies}) == 192
    assert len({r["sha"] for r in movies}) == len(
        {(r["seed"], r["sha"]) for r in movies}
    )
    with ProcessPoolExecutor(int(os.environ.get("CAP_DECODER", "2"))) as pool:
        pairs = [r for chunk in pool.map(compare, hands) for r in chunk]
    out = {
        "proof": sha256(b"".join(meta)).hexdigest(),
        "clips": len(movies),
        "unique": len({r["sha"] for r in movies}),
        "rgbVideos": sum(r["decodedRGB"] == r["feed"] for r in movies),
        "framesRGB": sum(r["frames"] for r in movies if not r["crf"]),
        "results": {
            f"{tag}/{crf}": summarize(
                [r for r in pairs if r["tag"] == tag and r["crf"] == crf]
            )
            for tag in GROUPS
            for crf in CRFS
        },
    }
    print(json.dumps(out, indent=2))
    (HERE / "Pixeles454.json").write_text(
        json.dumps(dict(out, pairs=pairs), separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    main()

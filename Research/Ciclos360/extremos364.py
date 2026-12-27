"""Diagnóstico adicional de compresión extrema tras fijar el modelo. Sin reajustes."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import product
from unittest.mock import patch

import cv2 as cv
import numpy as np

from banco360 import HERE, SETS, B
from experto361 import MODEL, score
from observabilidad360 import visual

FOLDER = B / "optica364"
LEVELS = (32, 36, 40, 42)


def render(seed):
    import banco354

    import factorial362 as f

    levels = tuple(product(("estable", "descenso"), (0,), LEVELS))
    with patch.object(f, "B", FOLDER), patch.object(f, "FACTORS", levels):
        banco354.B = FOLDER
        banco354.init()
        f.create(seed)
    return seed


def evaluate(seed):
    from reposo69 import decode, segment
    from scipy.special import expit

    cv.setNumThreads(1)
    base = json.loads((B / f"meta/{seed}.json").read_text())
    more = json.loads((FOLDER / f"meta/{seed}.json").read_text())
    model = json.loads(MODEL.read_text())["codec"]
    pairs = {}
    feeds = {}
    for r in base + more:
        if r["motion"]:
            continue
        k = r["family"], r["case"], r["light"]
        assert feeds.setdefault(k, r["feed"]) == r["feed"]
        pairs.setdefault((r["family"], r["light"], r["crf"]), {})[r["case"]] = r
    assert len(pairs) == 24
    rows = []
    for (fam, light, crf), pair in pairs.items():
        out = {"seed": seed, "family": fam, "light": light, "crf": crf}
        inputs = []
        paths = []
        for k in ("llega", "detenida"):
            r = pair[k]
            path = (FOLDER if crf in LEVELS else B) / "clips" / (r["key"] + ".mp4")
            assert sha256(path.read_bytes()).hexdigest() == r["sha"]
            paths.append(path)
            t, x = decode(path)
            s = segment(t, x)
            features = visual(path, s["start"]) if isinstance(s, dict) else None
            out["risk_" + k] = (
                float(expit(score(features, model))) if features else None
            )
            out["feed_" + k] = r["feed"]
            inputs.append(r["sha"])
        out["equalFeed"] = out["feed_llega"] == out["feed_detenida"]
        out["equalFile"] = inputs[0] == inputs[1]
        if out["equalFile"]:
            assert paths[0].read_bytes() == paths[1].read_bytes()
        streams = [
            cv.VideoCapture(str(p), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
            for p in paths
        ]
        counter = 0
        total = 0
        try:
            while True:
                (v, x), (w, y) = [cap.read() for cap in streams]
                assert v == w
                if not v:
                    break
                total += 1
                counter += int(not np.array_equal(x, y))
        finally:
            for cap in streams:
                cap.release()
        assert total == round(r["start"] * 30) + 301
        out["differentFrames"] = counter
        rows.append(out)
    return rows


def main():
    for d in ("clips", "meta"):
        (FOLDER / d).mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(3) as pool:
        if sys.argv[1] == "crear":
            for i in pool.map(render, SETS["factor"]):
                print(i, flush=True)
        else:
            rows = []
            for group in pool.map(evaluate, SETS["factor"]):
                rows.extend(group)
                print(len(rows), flush=True)
            with (HERE / "Extremos364.csv").open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(rows)


if __name__ == "__main__":
    main()

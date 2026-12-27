"""Localizar dónde desaparecen las diferencias entre trayectorias opuestas."""

import json
import cv2 as cv
import numpy as np
from banco532 import b
from rutas532 import HERE
from optica528 import W, H


def pair(r, q):
    source = json.loads((b.ROOT / f"meta/{r['seed']}.json").read_text())
    start = next(m["start"] for m in source if m["key"] == r["key"])
    a, c = [
        cv.VideoCapture(
            str(b.ROOT / "clips" / (v["key"] + ".mp4")),
            cv.CAP_FFMPEG,
            [cv.CAP_PROP_N_THREADS, 1],
        )
        for v in (r, q)
    ]
    lo = round((start - r["pre"]) * 30)
    for v in a, c:
        v.set(cv.CAP_PROP_POS_FRAMES, lo)
    changed = [0, 0, 0]
    u, v = (np.array(r["center"]) * [W, H]).round().astype(int)
    radius = round(r["radius"] * W)
    for _ in range(round((r["pre"] + r["available"]) * 30) + 1):
        ok, f = a.read()
        valid, g = c.read()
        assert ok and valid
        changed[0] += int(not np.array_equal(f, g))
        h, j = [cv.resize(z, (W, H), interpolation=cv.INTER_AREA) for z in [f, g]]
        changed[1] += int(not np.array_equal(h, j))
        delta = (
            h[max(0, v - radius) : v + radius, max(0, u - radius) : u + radius]
            != j[max(0, v - radius) : v + radius, max(0, u - radius) : u + radius]
        )
        changed[2] += int(delta.any())
    a.release()
    c.release()
    return changed


if __name__ == "__main__":
    with np.load(HERE / "Examen532.npz") as f:
        x = f["x"]
        rows = json.loads(str(f["meta"]))
    ids = [
        i
        for i, r in enumerate(rows)
        if r["T"] and r["T"] <= r["available"] and np.array_equal(x[i], x[i + 3])
    ]
    res = [
        dict(index=i, crf=rows[i]["crf"], changed=pair(rows[i], rows[i + 3]))
        for i in ids
    ]
    (HERE / "Gemelos532.json").write_text(json.dumps(res, indent=2) + "\n")
    print(np.sum(np.array([r["changed"] for r in res]) > 0, axis=0))

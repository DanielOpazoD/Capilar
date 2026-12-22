"""Tres comparaciones elegidas por su desenlace. Solo sintéticos locales."""

import base64
import json
from pathlib import Path

import cv2 as cv
import numpy as np

from respaldo334 import PARAM, apply

ROOT = Path(__file__).resolve().parent
B = ROOT.parents[1] / "build/ciclos330"


def show(r):
    if not r["334"]:
        return "Sin lectura"
    if not r["side"]:
        return "Lado incierto"
    if r["side"] == 1:
        return "≥8 s"
    return f"{r['334']['t90']:.2f} s".replace(".", ",")


def one(group, seed, slots):
    cfg = json.loads(PARAM.read_text())
    source = json.loads((B / "resultados" / (group + ".json")).read_text())
    pair = [
        next(r for r in source if r["seed"] == seed and r["slot"] == slot)
        for slot in slots
    ]
    assert pair[0]["start"] == pair[1]["start"]
    start = round(pair[0]["start"] * 30)
    path = B / group / ("clips" if group == "reto" else "reto/clips")
    films = []
    cams = []
    for r in pair:
        p = path / (r["key"] + ".mp4")
        cams.append(cv.VideoCapture(str(p), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1]))
        label = (
            f"T90 de {r['T']:.2f} s"
            if r["T"]
            else f"Se detiene al {100 * (1 - r['ceiling']):.2f} %"
        ).replace(".", ",")
        films.append(
            {
                "key": r["key"],
                "movie": base64.b64encode(p.read_bytes()).decode("ascii"),
                "truth": label,
                "v": show(r),
                "w": show(apply(r, cfg)),
            }
        )
    assert all(
        c.get(cv.CAP_PROP_FPS) == 30
        and int(c.get(cv.CAP_PROP_FRAME_COUNT)) >= start + 298
        for c in cams
    )
    diffs = []
    for i in range(start + 298):
        a, b = [c.read()[1] for c in cams]
        assert a is not None and a.shape == b.shape
        if i >= start:
            d = cv.absdiff(a, b)
            diffs.append(int(np.any(d, axis=-1).sum()))
    for c in cams:
        c.release()
    first = next(i for i, n in enumerate(diffs) if n)
    return {
        "seed": seed,
        "films": films,
        "first": first,
        "changed": diffs,
        "start": start,
    }


if __name__ == "__main__":
    examples = {
        "alarma": one("frontera", 27700015, [6, 7]),
        "tiempo": one("reto", 27900015, [0, 1]),
        "acierto": one("reto", 27900022, [0, 3]),
    }
    assert examples["alarma"]["first"] == 249
    for k, v in examples.items():
        print(k, v["first"], [(f["truth"], f["v"], f["w"]) for f in v["films"]])
    (ROOT / "Casos335.json").write_text(
        json.dumps(examples, separators=(",", ":"), ensure_ascii=False) + "\n"
    )

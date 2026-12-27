"""Reproducir la falsa alarma observada y su recuperación emparejada en la auditoría."""

import base64
import csv
import hashlib
import json

import numpy as np

from contraste323 import BASE, EXAMPLE, HERE


def export():
    import cv2 as cv

    with (HERE / "Identidad323.csv").open() as f:
        pair = next(r for r in csv.DictReader(f) if r["control"] == EXAMPLE)
    name = pair["bank"]
    rows = {
        r["key"]: r
        for r in json.loads((BASE / "resultados" / (name + ".json")).read_text())
    }
    clips = []
    files = []
    for role in ["event", "control"]:
        row = rows[pair[role]]
        path = BASE / name / "reto/clips" / (row["key"] + ".mp4")
        data = path.read_bytes()
        clips.append(
            {
                "video": base64.b64encode(data).decode(),
                "sha": hashlib.sha256(data).hexdigest(),
                "onset": row["start"],
                "time": row["322"]["t90"],
                "key": row["key"],
            }
        )
        files.append(cv.VideoCapture(str(path)))
    assert all(cap.get(cv.CAP_PROP_FPS) == 30 for cap in files)
    diff = []
    for _ in range(int(pair["frames"])):
        a, b = (cap.read()[1] for cap in files)
        d = cv.absdiff(a, b)
        diff.append(int(d.max()))
    for cap in files:
        cap.release()
    assert np.count_nonzero(diff) == int(pair["changed"])
    assert clips[0]["onset"] == clips[1]["onset"]
    assert (
        abs(
            diff.index(next(v for v in diff if v)) / 30
            - clips[0]["onset"]
            - float(pair["first"])
        )
        < 1e-5
    )
    out = {
        "T": float(pair["T"]),
        "stop": 1 - float(pair["ceiling"]),
        "clips": clips,
        "maxdiff": diff,
        "n": int(pair["changed"]),
    }
    (HERE / "Ejemplo323.json").write_text(json.dumps(out, allow_nan=False) + "\n")
    print([clip["time"] for clip in clips], len(diff), max(diff))


if __name__ == "__main__":
    export()

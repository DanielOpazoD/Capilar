"""Incluir exclusivamente pares sintéticos con misma mano y distinto desenlace."""

import base64
import hashlib
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from atlas181 import M
from diagnostico317 import physical
from extraer314 import init
from registro313 import windows
from trayectoria306 import sample

ROOT = Path(__file__).resolve().parent
BUILD = ROOT.parents[1] / "build/ciclos324"


def render(a, b):
    assert a["seed"] == b["seed"] and a["T"] and not b["T"]
    home = BUILD / a["group"] / "reto"
    ref = {
        z["key"]: z for z in json.loads((home / (str(a["seed"]) + ".json")).read_text())
    }
    clips = []
    tracks = []
    caps = []
    for item in [a, b]:
        r = ref[item["key"]]
        path = home / "clips" / (item["key"] + ".mp4")
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == item["nativeSHA"] == r["sha"]
        caps.append(
            cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        )
        signal = sample(path)
        xy = signal["zones"][1:, :, :2]
        onset = float(signal["start"])
        frames, _, t = windows(path)
        assert abs(t - onset) < 1e-6
        target, _ = physical(path, r, frames, t)
        q = M.T @ target[1:, :127, :2]
        tracks.append(
            {
                "xy": xy.astype(float).round(3).tolist(),
                "onset": onset,
                "target": q.astype(float).round(3).tolist(),
                "medianPixels": float(np.median(np.linalg.norm(q - xy, axis=2))),
            }
        )
        clips.append(
            {
                "sha": r["sha"],
                "video": base64.b64encode(data).decode("ascii"),
                "time": (item["native"]["328"] or {}).get("t90"),
                "direct": (item["rgb"]["328"] or {}).get("t90"),
                "onset": item["start"],
            }
        )
    dif = []
    while True:
        ok, x = caps[0].read()
        yes, y = caps[1].read()
        assert ok == yes
        if not ok:
            break
        dif.append(int(cv.norm(x, y, cv.NORM_INF)))
    for cap in caps:
        cap.release()
    assert len(dif) == 301 + round(a["start"] * 30)
    return {
        "T": a["T"],
        "stop": 1 - b["ceiling"],
        "tracks": tracks,
        "maxdiff": dif,
        "n": sum(d > 0 for d in dif),
        "clips": clips,
    }


if __name__ == "__main__":
    init()
    rows = json.loads((ROOT / "Fallos329.json").read_text())
    out = {}
    for tag, s in (("alarma", 27400068), ("igual", 27200022), ("acierto", 27200003)):
        out[tag] = render(*(r for r in rows if r["seed"] == s))
        print(tag, [t["medianPixels"] for t in out[tag]["tracks"]])
    (ROOT / "Visor329.json").write_text(
        json.dumps(out, separators=(",", ":"), allow_nan=False) + "\n"
    )

"""Mostrar el error de luz. La copia para el visor se codifica después de medir."""

import base64
import subprocess
from unittest.mock import patch

import cv2 as cv
import numpy as np
from banco72 import fields
from capas66 import save, sha
from paquete71 import sensors
from textura71 import extract

from banco74 import HERE, HOME, series
from base74 import read
from controles_b74 import model
from inferir74 import predict
from luz_temprana74 import Early
from politica_b74 import FROZEN


def encode(video, dest):
    w, h = [
        int(video.get(q)) for q in (cv.CAP_PROP_FRAME_WIDTH, cv.CAP_PROP_FRAME_HEIGHT)
    ]
    with subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-s",
            f"{w}x{h}",
            "-pix_fmt",
            "bgr24",
            "-r",
            "30",
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "1",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "12",
            str(dest),
        ],
        stdin=subprocess.PIPE,
    ) as proc:
        while True:
            ok, frame = video.read()
            if not ok:
                break
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        assert proc.wait() == 0
    video.release()


def example():
    folder = HOME / "visor"
    folder.mkdir(exist_ok=True)
    report = folder / "error.json"
    if report.exists():
        result = read(report)
        assert result["policy"] == sha(FROZEN)
        return result
    case = next(r for r in read(HERE / "LuzTemprana.json")["cases"] if r["new"])
    seed = case["hand"]
    name = "examen" if seed < 3241000 else "replica"
    src = HOME / "mixto" / name
    r = read(src / f"{seed}.json")[1]
    assert r["key"] == case["key"]
    path = src / "clips" / (case["key"] + ".mp4")
    assert sha(path) == r["sha"]
    conf, h, *_ = list(series(name, seed))[1]
    sim = fields(h, conf, np.arange(-1, 301) / 30)[3][1:]
    assert min(sim) > 0.1

    def view(label):
        m = model()
        z = m.analizar(path)
        raw, xy = extract(path, z["seg"], z["points"], diagnostic=True)
        q = z["obs"]
        x = sensors(raw[None], q["clean"], q["vis"])
        d = predict(m.models74, x, trace=True)[1][0, :, 0]
        return {
            "label": label,
            "truth": None,
            "a": z["review73"],
            "aa": z["first74"]["t90"] if z["first74"] else None,
            "b": z["event"]["t90"] if z["event"] else None,
            "start": r["start"],
            "offset": z["seg"]["start"] - r["start"],
            "xy": xy.round(3).tolist(),
            "ideal": np.round((1 - sim) * 100, 3).tolist(),
            "trace": np.round(100 * (1 - d.astype(float)), 3).tolist(),
            "glove": r["glove"],
        }

    a = view("Detención")
    with patch.object(cv, "VideoCapture", lambda f: Early(f, case["mode"], r)):
        b = view("Con cambio de luz")
    assert b["aa"] and not b["b"]
    other = folder / "luz.mp4"
    encode(Early(path, case["mode"], r), other)
    for z, p in zip((a, b), (path, other), strict=True):
        z["video"] = base64.b64encode(p.read_bytes()).decode("ascii")
    result = {
        "title": "Una luz engaña a los relojes",
        "why": "El pulpejo se detiene cerca del 86,5 % en ambas tomas. Una alteración de color a partir de 1,05 s engañó a 74A. Al comprobar si una variación óptica temprana podía explicar la señal, 74B se abstuvo. La copia ilustrativa se codificó después de medir.",
        "focus": b["aa"],
        "members": [a, b],
        "policy": sha(FROZEN),
    }
    save(report, result)
    return result


if __name__ == "__main__":
    print(example()["focus"])

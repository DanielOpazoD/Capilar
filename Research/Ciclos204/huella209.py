"""Experimento de información disponible en los píxeles. Fuera del lector."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import json

ROOT = Path(__file__).resolve().parent


def first(m, run):
    idx = np.flatnonzero(np.convolve(m, np.ones(run), mode="valid") == run)
    return int(idx[0] + run - 1) if len(idx) else None


def decode(hand):
    import cv2 as cv
    from rutas204 import U

    series = []
    for r in hand["clips"]:
        path = U / "frontera/reto/clips" / (r["key"] + ".mp4")
        cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        a = []
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            a.append(frame)
        cap.release()
        series.append(np.stack(a))
    output = []
    a = series[0]
    color = a[:, :, :, 2].astype("i2") - a[:, :, :, 1]
    for j, b in enumerate(series[1:], 1):
        absolute = np.any(a != b, axis=(1, 2, 3))
        delta = abs(color - b[:, :, :, 2] + b[:, :, :, 1])
        affected = (delta >= 2).sum(axis=(1, 2))
        visible = first(absolute, 1)
        assert visible == hand["first"]["0" + str(j)]
        output.append([visible, first(affected >= 16, 3), first(affected >= 64, 3)])
    return dict(seed=hand["seed"], first=output)


def summary(hands, readings):
    assert len(hands) == len(readings) == 64
    delay = []
    for hand, r in zip(hands, readings, strict=True):
        assert hand["seed"] == r["seed"]
        times = np.array(r["first"], float)
        delay.append((times - hand["k0"]) / 30 - hand["T"])
    delay = np.stack(delay)
    result = {}
    for i, key in enumerate(["pixel", "rg16", "rg64"]):
        reach = delay[:, :, i].max(axis=1)
        result[key] = [
            int((reach <= t + 1e-10).sum()) for t in (0, 0.125, 0.25, 0.5, 1, 2, np.inf)
        ]
    return result


if __name__ == "__main__":
    import sys

    hands = json.loads((ROOT / "frontera/Escenas.json").read_text())
    out = ROOT / "Huella.json"
    if "--decodificar" in sys.argv:
        with ProcessPoolExecutor(3) as pool:
            rows = list(pool.map(decode, hands))
        out.write_text(
            json.dumps(dict(rows=rows, summary=summary(hands, rows)), indent=1) + "\n"
        )
    report = json.loads(out.read_text())
    assert summary(hands, report["rows"]) == report["summary"]
    audit = json.loads((ROOT / "frontera/Integridad.json").read_text())
    assert [r["maxDetectableNoFP"] for r in audit["prefixes"]] == report["summary"][
        "pixel"
    ][:-1]
    print(report["summary"])

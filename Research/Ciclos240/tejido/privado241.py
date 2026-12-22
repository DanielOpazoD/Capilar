"""Visor local, con geometría inicial del detector 228 y cero cálculo de T90."""

import argparse
import json
import os
from pathlib import Path
from urllib.parse import quote

import cv2 as cv
import numpy as np

from mapa241 import GROUPS, Map241

cv.setNumThreads(1)


def frames(path):
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    if not cap.isOpened():
        raise ValueError("No se pudo abrir el archivo.")
    first = None
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            t = cap.get(cv.CAP_PROP_POS_MSEC) / 1000
            if first is None:
                first = t
            yield t - first, frame
    finally:
        cap.release()


def locate(path):
    from visor228 import c, choose, describe, grid

    ts, x = c.atlas80.decode(path)
    features = describe(ts, x)
    key = choose(features)
    if not key:
        raise ValueError("No se encontró una retirada fiable.")
    withdrawal = features["t"]
    for t, frame in frames(path):
        if t - withdrawal >= 0.58:
            h, w = frame.shape[:2]
            points = grid(
                cv.resize(frame, (288, 512), interpolation=cv.INTER_AREA), features[key]
            ) * [w / 288, h / 512]
            return {
                "release": float(withdrawal),
                "ref": float(t),
                "center": points[0].tolist(),
                "axis": (points[7] - points[0]).tolist(),
                "w": w,
                "h": h,
            }
    raise ValueError("Faltan imágenes posteriores a la retirada.")


def summarize(path, geo):
    ref = next(f for t, f in frames(path) if abs(t - geo["ref"]) < 1e-6)
    engine = Map241(ref, geo["center"], geo["axis"])
    rows = []
    for t, frame in frames(path):
        dt = t - geo["release"]
        if dt < -0.001:
            continue
        if dt > 9.9:
            break
        sample = engine.read(frame)
        if dt < 0.42:
            sample.valid[:] = False
        values = []
        for i, point in enumerate(sample.xy):
            if not sample.valid[i]:
                values.append(None)
                continue
            values.append(
                [
                    *np.round(point.astype(float), 1).tolist(),
                    round(float(sample.green[i]), 5),
                    round(float(sample.quality[i]), 3),
                    int(sample.red_clipped[i]),
                    round(float(sample.blue[i]), 5)
                    if np.isfinite(sample.blue[i])
                    else None,
                ]
            )
        rows.append(
            {
                "t": round(t, 6),
                "points": values,
                "summary": [sample.summary(k) for k in GROUPS],
            }
        )
    return {**geo, "rows": rows}


def private_text(path, string):
    if path.is_symlink():
        raise ValueError("La salida privada no admite enlaces")
    fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w") as f:
        os.fchmod(fd, 0o600)
        f.write(string)


def render(data, path, dest):
    media = quote(os.path.relpath(path, dest.parent), safe="/.")
    text = Path(__file__).with_name("Mapa.in.html").read_text()
    private_text(
        dest,
        text.replace("@@MEDIA@@", media).replace(
            "@@DATA@@", json.dumps(data, allow_nan=False, separators=(",", ":"))
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video", type=Path)
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    if (
        args.dest.suffix.lower() != ".html"
        or args.dest.resolve() == args.video.resolve()
    ):
        p.error("La salida debe ser un archivo HTML independiente.")
    render(summarize(args.video, locate(args.video)), args.video, args.dest)

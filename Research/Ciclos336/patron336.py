"""Comprobación privada de la rampa después de codificar un patrón sintético plano."""

import argparse
import csv
import json
import subprocess
import tempfile
from pathlib import Path

import cv2 as cv
import numpy as np

import calibrar336
from camara337 import PROFILE, geometry


def witness(file, trace):
    check = calibrar336.capture(file, trace)
    if calibrar336.profile(check) != PROFILE:
        raise ValueError("La toma no corresponde al perfil congelado")
    with trace.open() as f:
        points = {int(r["frame"]): r for r in csv.DictReader(f)}
    cap = cv.VideoCapture(str(file), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    color = []
    red = []
    try:
        for i in range(max(points) + 1):
            ok, im = cap.read()
            if not ok:
                raise ValueError("Faltan cuadros")
            if i not in points:
                continue
            r = points[i]
            rgb = cv.resize(im, (180, 320), interpolation=cv.INTER_AREA)[:, :, ::-1]
            radius = float(r["diametro_px"]) / 2
            color.append(
                calibrar336.patch(
                    rgb, float(r["ref_x"]), float(r["ref_y"]), radius * 0.125
                )[0]
            )
            x, y = round(float(r["x"]) * 180), round(float(r["y"]) * 320)
            yy, xx = np.ogrid[:320, :180]
            red.append(
                np.mean(
                    rgb[(xx - x) ** 2 + (yy - y) ** 2 <= (radius * 0.19) ** 2, 0] >= 252
                )
            )
    finally:
        cap.release()
    return np.array(color), float(np.mean(red)), check


def pattern(level, n, crf, folder):
    # Un patrón digital independiente del generador anatómico, con textura suave fija.
    y, x = np.mgrid[:192, :108]
    paper = level + np.random.default_rng(336).normal(size=(*y.shape, 1)) * 2.5
    paper += (((x // 20 + y // 20) % 2)[..., None] - 0.5) * 4
    paper = paper.round().clip(0, 255).astype("uint8")
    path = folder / "test.mp4"
    shifts, gain = geometry(108, 0, 301, 336)
    out = {}
    for k in ("plano", "perfil"):
        args = [
            "ffmpeg",
            "-y",
            "-nostdin",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-s",
            "108x192",
            "-r",
            "30",
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "1",
            "-preset",
            "veryfast",
            "-crf",
            str(crf),
            "-pix_fmt",
            "yuv420p",
            "-tune",
            "zerolatency",
            "-x264-params",
            "bframes=0:rc-lookahead=0:mbtree=0:scenecut=0",
            str(path),
        ]
        frames = []
        for i, (dx, dy) in enumerate(shifts[:n]):
            im = cv.warpAffine(
                paper,
                np.array([[1, 0, dx], [0, 1, dy]], "f"),
                (108, 192),
                borderMode=cv.BORDER_REPLICATE,
            )
            if k == "perfil":
                im = (im * gain[i]).round().clip(0, 255).astype("uint8")
            frames.append(im.tobytes())
        subprocess.run(args, input=b"".join(frames), check=True)
        cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        data = []
        try:
            for dx, dy in shifts[:n]:
                ok, im = cap.read()
                assert ok
                roi = cv.getRectSubPix(im, (11, 11), (float(50 + dx), float(90 + dy)))
                data.append(roi.mean((0, 1))[::-1])
        finally:
            cap.release()
        out[k] = np.array(data)
    return out


def main():
    p = argparse.ArgumentParser()
    for k in ("video", "trace", "out"):
        p.add_argument(k, type=Path)
    args = p.parse_args()
    a, red, info = witness(args.video, args.trace)
    assert len(a) == 52

    def initial(z):
        return np.median(z[:7:2], axis=0)

    def normalize(z):
        return z / initial(z)

    def score(z):
        return round(
            float(np.mean(abs(normalize(z)[1::2] - normalize(a)[1::2]))) * 100, 3
        )

    results = {}
    with tempfile.TemporaryDirectory() as folder:
        for crf in (18, 25, 32):
            results[str(crf)] = {
                k: score(z)
                for k, z in pattern(initial(a), len(a), crf, Path(folder)).items()
            }
    public = {
        "decoded": info["decoded"],
        "frames": len(a),
        "span": PROFILE["span"],
        "red": round(red, 3),
        "anyChannel": round(info["clipCenter"], 3),
        "oddBefore": {k: round(v * 100, 3) for k, v in info["witnessErrorOdd"].items()},
        "oddAfter": results,
    }
    with args.out.open("x") as f:
        f.write(json.dumps(public, indent=2) + "\n")
    print(public)


if __name__ == "__main__":
    main()

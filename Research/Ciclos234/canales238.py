"""Contrastar la proximidad al límite RGB con la señal YUV 4:2:0 BT.709 del archivo."""

from pathlib import Path
import argparse, subprocess, json
import numpy as np
import cv2 as cv


def probe(path):
    args = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height,pix_fmt,color_range,color_space:stream_side_data=rotation:frame=best_effort_timestamp_time",
        "-of",
        "json",
        str(path),
    ]
    m = json.loads(subprocess.check_output(args))
    s = m["streams"][0]
    if (s["color_space"], s["color_range"], s["pix_fmt"]) != ("bt709", "tv", "yuv420p"):
        raise ValueError(
            "Esta comprobación requiere YUV420 de 8 bits, BT.709 y rango de video."
        )
    times = np.array([float(f["best_effort_timestamp_time"]) for f in m["frames"]])
    rot = next(
        (v["rotation"] for v in s.get("side_data_list", []) if "rotation" in v), 0
    )
    w, h = s["width"], s["height"]
    if rot % 180:
        w, h = h, w
    return times - times[0], w, h


def channels(yuv):
    y = (yuv[..., 0] - 16.0) / 219
    cb = (yuv[..., 1] - 128.0) / 224
    cr = (yuv[..., 2] - 128.0) / 224
    red = y + 1.5748 * cr
    blue = y + 1.8556 * cb
    green = (y - 0.2126 * red - 0.0722 * blue) / 0.7152
    return np.stack((red, green, blue), axis=-1)


def measure(path, d):
    times, w, h = probe(path)
    points = d["samples"]
    args = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-i",
        str(path),
        "-map",
        "0:v:0",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "yuv420p",
        "-f",
        "rawvideo",
        "-",
    ]
    j = 0
    count = w * h
    rgb = []
    with subprocess.Popen(args, stdout=subprocess.PIPE) as proc:
        for time in times:
            b = proc.stdout.read(count * 3 // 2)
            if len(b) != count * 3 // 2:
                raise ValueError("Falta un cuadro decodificado")
            if j == len(points) or abs(points[j]["t"] - time) > 0.001:
                continue
            raw = np.frombuffer(b, dtype=np.uint8)
            y = raw[:count].reshape(h, w)
            u, v = raw[count:].reshape(2, h // 2, w // 2)
            grid = np.stack(
                [
                    cv.resize(a.astype("f"), (288, 512), interpolation=cv.INTER_AREA)
                    for a in (y, u, v)
                ],
                2,
            )
            x = channels(grid)
            sample = []
            for p in points[j]["xy"][:13]:
                if p is not None:
                    px, py = np.rint(p).astype(int)
                    sample.append(
                        np.median(x[py - 4 : py + 5, px - 4 : px + 5], axis=(0, 1))
                    )
            rgb.extend(sample)
            j += 1
        proc.stdout.close()
    if proc.returncode or j != len(points):
        raise ValueError("Los tiempos o cuadros del visor no coinciden con el archivo.")
    rgb = np.stack(rgb)
    return dict(
        points=len(rgb),
        frames=j,
        redViewer=sum(r["saturated"] for r in points),
        nearLimit=(rgb >= 254 / 255).sum(0).tolist(),
        aboveRange=(rgb > 1).sum(0).tolist(),
        rangeRed=np.quantile(rgb[:, 0], [0, 0.5, 1]).tolist(),
    )


if __name__ == "__main__":
    from privado238 import inspect

    p = argparse.ArgumentParser()
    p.add_argument("video", type=Path)
    path = p.parse_args().video
    print(measure(path, inspect(path)))

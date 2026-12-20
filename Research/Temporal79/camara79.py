"""Cámara de estrés a resolución nativa. Banco sintético de desarrollo, una sola hebra por proceso."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import cv2 as cv
import numpy as np
import torch
from entrada78 import single
from inferir78 import predict
from lector78 import Lector78
from rasgos77 import describe

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build"
HOME = BUILD / "r79" / "camara"
SOURCE = BUILD / "r77" / "ciega77"
ARMS = ("original", "codec", "calida", "rodilla")
SEEDS = [
    3500001,
    3500002,
    3501001,
    3501002,
    3500006,
    3500004,
    3501004,
    3501005,
    3500008,
    3500005,
    3501006,
    3501007,
    3500010,
    3500007,
    3501011,
    3501008,
]
GRID = 0.50 + 0.25 * np.arange(38)
torch.set_num_threads(1)
cv.setNumThreads(1)


def jobs():
    for seed in SEEDS:
        name = "replica" if seed >= 3501000 else "examen"
        folder = SOURCE / name
        meta = json.loads((folder / f"{seed}.json").read_text())
        for j in range(4):
            m = meta[j]
            assert (
                m["seed"] == seed
                and m["fps"] == 30
                and (m["T"] is not None) == (j % 2 == 0)
            )
            path = folder / "clips" / (m["key"] + ".mp4")
            assert hashlib.sha256(path.read_bytes()).hexdigest() == m["sha"]
            yield path, m, j


def frames(path):
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        assert cap.isOpened()
        for i in range(int(cap.get(cv.CAP_PROP_FRAME_COUNT))):
            ok, frame = cap.read()
            assert ok
            yield i, frame
    finally:
        cap.release()


def writer(path, w, h):
    args = [
        "ffmpeg",
        "-y",
        "-nostdin",
        "-v",
        "error",
        "-threads",
        "1",
        "-filter_threads",
        "1",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{w}x{h}",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "23",
        "-pix_fmt",
        "yuv420p",
        "-tune",
        "zerolatency",
        "-threads",
        "1",
        "-x264-params",
        "bframes=0:rc-lookahead=0:mbtree=0:scenecut=0",
        str(path),
    ]
    return subprocess.Popen(args, stdin=subprocess.PIPE)


def lut(linear, wb, meter, phase):
    # BGR. Todas las salidas en el mismo cuadro comparten el mismo fotómetro y el mismo blanco.
    lamp = 1.0 + 0.04 * np.sin(phase * 1.3) + 0.018 * np.sin(phase * 7.7)
    flux = (
        linear[:, None]
        * meter
        * lamp
        * wb[None, :]
        * np.array([1.04, 1.30, 2.25])[None, :]
    )
    # Compresión continua con derivada uno en la transición. Antes de cuantizar.
    soft = np.minimum(flux, 0.72) + 0.28 * (
        1 - np.exp(-np.maximum(0, flux - 0.72) / 0.28)
    )

    def encode(a):
        return (
            np.rint(255 * np.clip(a, 0, 1) ** (1 / 2.2))
            .astype("uint8")
            .reshape(1, 256, 3)
        )

    return encode(flux), encode(soft), flux


def zones(path, seg, p):
    # El centro de cada ventana lo da el seguimiento original del lector, sin usar T90.
    if seg is None or p is None:
        return {}
    return {
        round((seg["start"] + t) * 30): q
        for t, q in zip(GRID, p["xy"][14:], strict=True)
    }


def patches(frame, xy):
    h, w = frame.shape[:2]
    c = np.rint((xy + 0.5) * np.array([w / 48, h / 80]) - 0.5).astype(int)
    delta = np.array([(a, b) for a in range(-1, 2) for b in range(-1, 2)])
    ix = c[:, None, :] + delta[None, :, :]
    return frame[ix[..., 1].clip(0, h - 1), ix[..., 0].clip(0, w - 1)][
        :, :, ::-1
    ]  # RGB


def transform(path, dest, areas):
    linear = (np.arange(256) / 255.0) ** 2.2
    wb = np.ones(3)
    meter = 1.20
    writers = {}
    source = []
    ceiling = []
    predicted = []
    gains = []
    try:
        for i, im in frames(path):
            if i == 0:
                h, w = im.shape[:2]
                writers = {k: writer(dest[k], w, h) for k in ARMS[1:]}
            hard, soft, flux = lut(linear, wb, meter, i / 30.0)
            views = dict(codec=im, calida=cv.LUT(im, hard), rodilla=cv.LUT(im, soft))
            if i in areas:
                rgb = patches(im, areas[i])
                source.append(rgb)
                ceiling.append(flux[rgb, np.array([2, 1, 0])] >= 1)
                predicted.append(
                    np.stack([patches(views[k], areas[i]) for k in ARMS[1:]])
                )
            for key, proc in writers.items():
                proc.stdin.write(views[key].tobytes())
            # Medición dispersa sin recorte, usada exclusivamente por el controlador del cuadro siguiente.
            met = linear[im[::8, ::8]].mean(axis=(0, 1))
            grey = met @ np.array([0.0722, 0.7152, 0.2126])
            target = np.clip(0.23 / max(grey, 0.015), 0.86, 1.70)
            meter += (target - meter) * (1 - np.exp(-1 / (30 * 0.52)))
            goal = np.clip((met.mean() / np.maximum(0.01, met)) ** 0.14, 0.90, 1.10)
            wb += (goal - wb) * (1 - np.exp(-1 / (30 * 0.89)))
            gains.append([meter, *wb[::-1]])
    finally:
        for proc in writers.values():
            proc.stdin.close()
        errors = [proc.wait() for proc in writers.values()]
        if any(errors):
            raise RuntimeError(f"Códec {errors}")
    return dict(
        raw=np.asarray(source),
        fluxClip=np.asarray(ceiling),
        preCodec=np.asarray(predicted),
        gains=np.asarray(gains),
    )


def profile(reader, path):
    out = reader.analizar(path)
    x = single(path, out)
    e = out["event"]
    fields = dict(
        emission=float(e["t90"]) if e else None,
        at=float(e["at"]) if e else None,
        profile=x is not None,
        origin=None if not out.get("seg") else float(out["seg"]["start"]),
        reason=out.get("reason78", ""),
    )
    if x is not None:
        p = predict(reader.models78, x[None]).mean(1)
        cross, time = describe(p)[0, :2]
        fields.update(prob=float(cross), time=float(time))
    return fields, x, out


def work(reader, path, m, j):
    root = HOME / m["key"]
    root.mkdir(exist_ok=True, parents=True)
    file = root / "res.json"
    if file.exists():
        return
    dest = {k: root / (k + ".mp4") for k in ARMS}
    dest["original"] = path
    rec = {}
    arrays = {}
    for k in ARMS:
        rec[k], x, out = profile(reader, dest[k])
        if x is not None:
            arrays[k] = x
        if k == "original":
            a = zones(path, out.get("seg"), out.get("points"))
            arrays.update(transform(path, dest, a))
        if a:
            pix = (
                arrays["raw"]
                if k == "original"
                else np.array(
                    [patches(im, a[i]) for i, im in frames(dest[k]) if i in a]
                )
            )
            assert pix.shape == (38, 13, 9, 3)
            arrays["pix_" + k] = pix
    np.savez_compressed(root / "datos.npz", **arrays)
    tmp = file.with_suffix(".tmp")
    result = dict(
        seed=m["seed"],
        key=m["key"],
        index=j,
        T=m["T"],
        start=m["start"],
        glove=m["glove"],
        mode=m["mode"],
        arms=rec,
    )
    tmp.write_text(json.dumps(result, allow_nan=False, indent=1))
    tmp.replace(file)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", type=int, default=0)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    torch.set_num_interop_threads(1)
    assert 0 <= args.worker < args.workers
    reader = Lector78()
    for i, (path, m, j) in enumerate(jobs()):
        if i % args.workers != args.worker:
            continue
        work(reader, path, m, j)
        print(i, m["seed"], j, flush=True)

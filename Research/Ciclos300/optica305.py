"""Crear copias cromáticas y volver a rastrearlas sin transferir el origen al lector."""

import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import lector292
import numpy as np
from rutas282 import BUILD, read

CACHE = BUILD / "ciclos300"
DEST = CACHE / "optica"


def extract(path):
    def capture(a, raw):
        return [dict(raw=raw, **a)]

    with patch.object(lector292, "batch", capture):
        item = lector292.analyze(path)
    if "raw" not in item:
        return {}
    return item


def jobs():
    folder = CACHE / "examen/reto"
    for mode in ("neutral", "spot", "warm", "cool"):
        for seed in range(25100001, 25100013):
            for r in read(folder / f"{seed}.json"):
                yield folder / "clips" / (r["key"] + ".mp4"), r["start"], mode


def process(job):
    path, start, mode = job
    dest = DEST / (path.stem + "-" + mode + ".npz")
    if dest.exists():
        return
    if not path.is_file():
        raise FileNotFoundError(path)
    t = f"clip((T-{start})/9.9,0,1)"
    if mode == "neutral":
        slope = "0"
    elif mode == "spot":
        slope = f".034*{t}*exp(-12*((X/W-.44-.11*cos(7*{t}))^2+(Y/H-.46)^2))"
    elif mode in ("warm", "cool"):
        gain = 0.022 if mode == "warm" else -0.022
        slope = f"{gain}*sin(PI*{t})*exp(-4*((X/W-.47)^2+(Y/H-.44)^2))"
    else:
        raise ValueError(mode)
    expr = f"format=gbrp,geq=r='r(X,Y)*(1+{slope})':g='g(X,Y)*(1-{slope})':b='b(X,Y)',format=yuv420p"
    with TemporaryDirectory(dir=DEST) as temp:
        f = Path(temp) / "video.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-threads",
                "1",
                "-i",
                str(path),
                "-filter_threads",
                "1",
                "-vf",
                expr,
                "-an",
                "-c:v",
                "libx264",
                "-crf",
                "14",
                "-threads",
                "1",
                str(f),
            ],
            check=True,
        )
        data = extract(f)
        tmp = dest.with_suffix(".tmp.npz")
        np.savez(tmp, **data)
        tmp.replace(dest)


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as pool:
        for i, _ in enumerate(pool.map(process, jobs()), 1):
            if i % 24 == 0:
                print(i, flush=True)

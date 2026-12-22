"""Segundo pase de compresión H.264 sobre cuartetos completos. Los MP4 se quedan en el Mac."""

import hashlib
import json
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from gemelos318 import BUILD, SEEDS, SPLIT

DEST = BUILD.parent / "compresion"
HERE = Path(__file__).resolve().parent
CRF = 31


def code(seed, j):
    return hashlib.sha256(f"gemelos318/{seed}/{j}".encode()).hexdigest()[:24]


def encode(src, dst):
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-y",
        "-threads",
        "1",
        "-i",
        str(src),
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-preset",
        "veryfast",
        "-crf",
        str(CRF),
        "-pix_fmt",
        "yuv420p",
        "-tune",
        "zerolatency",
        "-x264-params",
        "bframes=0:rc-lookahead=0:mbtree=0:scenecut=0",
        str(dst),
    ]
    subprocess.run(cmd, check=True, timeout=90)


def work(seed):
    from atlas181 import detail
    from datos186 import transform
    from local142 import registered

    dst = DEST / f"{seed}.npz"
    if dst.exists():
        return
    raw = []
    sums = []
    with np.load(BUILD / f"{seed}.npz", allow_pickle=False) as r:
        for j in range(4):
            name = code(seed, j) + ".mp4"
            p = BUILD / "clips" / name
            assert hashlib.sha256(p.read_bytes()).hexdigest() == r["sha"][j]
            compressed = DEST / name
            encode(p, compressed)
            sums.append(hashlib.sha256(compressed.read_bytes()).hexdigest())
            x, _ = registered(compressed)
            if x is not None:
                raw.append(x)
    x = (
        transform(detail(np.stack(raw))).astype("f")
        if len(raw) == 4
        else np.empty(0, "f")
    )
    assert not x.size or (x.shape == (4, 38, 92) and np.isfinite(x).all())
    np.savez(dst, x=x, sha=sums)
    return seed


def start():
    import cv2 as cv
    import torch

    torch.set_num_threads(1)
    cv.setNumThreads(1)


def collect():
    details = []
    for s in SEEDS:
        out = {"seed": s, "split": "train" if s < SPLIT else "validation"}
        for group, folder in [("native", BUILD), ("encoded", DEST)]:
            with np.load(folder / f"{s}.npz", allow_pickle=False) as f:
                x = f["x"]
                out[group] = {
                    "available": bool(x.size),
                    "identical": int(f["sha"][0] == f["sha"][3])
                    + int(f["sha"][1] == f["sha"][2]),
                    "profileGap": [
                        float(np.mean(np.abs(x[j] - x[3 - j]))) for j in range(2)
                    ]
                    if x.size
                    else None,
                }
        details.append(out)
    report = {"crf": CRF, "hands": details}
    (HERE / "Compresion319.json").write_text(
        json.dumps(report, allow_nan=False, indent=2) + "\n"
    )
    for name in ["native", "encoded"]:
        print(
            name,
            sum(d[name]["available"] for d in details),
            sum(d[name]["identical"] for d in details),
        )


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    end = time.monotonic() + 2700
    with ProcessPoolExecutor(2, initializer=start) as pool:
        remaining = set(SEEDS)
        while remaining:
            ready = [s for s in sorted(remaining) if (BUILD / f"{s}.npz").is_file()]
            if ready:
                list(pool.map(work, ready))
                remaining.difference_update(ready)
                print(len(SEEDS) - len(remaining), flush=True)
            elif time.monotonic() > end:
                raise TimeoutError(remaining)
            else:
                time.sleep(3)
    collect()

"""Extracción ciega. La referencia, el número de la mano y el códec no entran en los canales."""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import cv2 as cv
import numpy as np
from sensor534 import H, W

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build"
WORK = ROOT / "ciclos552"
SAMPLES = np.r_[np.arange(12, 67, 2), np.arange(72, 301, 6)]  # 28+39
LENGTH = 310
TEST = {
    "control": (31095001, 48),
    "replica": (31096001, 48),
    "lentos": (31097001, 32),
    "pausa": (31098001, 24),
}


def seq(lo, n):
    return list(range(lo, lo + n))


SETS = {
    "entrena": seq(31074001, 72)
    + seq(31075001, 72)
    + seq(31077001, 24)
    + seq(31078001, 24)
    + seq(31079001, 24)
    + seq(31065001, 16)
    + seq(31066001, 16)
    + seq(31067001, 16),
    "verifica": seq(31080001, 24) + seq(31064001, 8),
    "ajuste": seq(31084001, 32)
    + seq(31085001, 32)
    + seq(31092001, 96)
    + seq(31093001, 64)
    + seq(31094001, 32)
    + seq(31071001, 8)
    + seq(31072001, 8)
    + seq(31073001, 8),
    **{k: seq(*v) for k, v in TEST.items()},
}
assert len(set(sum(SETS.values(), []))) == sum(map(len, SETS.values()))


def folder(s):
    for k in TEST:
        if s in SETS[k]:
            return WORK / k
    if s >= 31092001:
        return ROOT / "ciclos546" / ("examen", "replica", "ondas")[s // 1000 - 31092]
    if s >= 31081001:
        return ROOT / "ciclos534"
    if s >= 31074001:
        return ROOT / "ciclos528"
    return ROOT / "ciclos516"


def bank(s):
    return folder(s) / ("banco526" if 31071001 <= s < 31074001 else "banco")


def frames(path, start=0, count=410):
    # Conservar el eje original en segundos. A partir de los primeros 2,2 s basta remuestrear a 5 Hz.
    from sensor534 import release

    movie = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    if not movie.isOpened() or abs(movie.get(cv.CAP_PROP_FPS) - 30) > 0.02:
        raise ValueError("Se requieren 30 fps")
    if start and not movie.set(cv.CAP_PROP_POS_FRAMES, start):
        raise ValueError("Corte")
    native = []
    small = []
    ts = []
    origin = None
    try:
        for frame in range(count):
            if not movie.grab():
                break
            stamp = movie.get(cv.CAP_PROP_POS_MSEC) * 0.001
            if frame == 64:
                origin = release(np.stack(small), np.asarray(ts) - ts[0])[0]
            if origin is not None and frame > origin + 72 and (frame - origin) % 6:
                continue
            ok, a = movie.retrieve()
            if not ok or abs(a.shape[1] / a.shape[0] - W / H) > 0.04:
                raise ValueError("Formato vertical")
            if abs(stamp - (ts[0] if ts else stamp) - frame / 30) > 0.009:
                raise ValueError("Cadencia irregular")
            native.append(a)
            small.append(cv.resize(a, (W, H), interpolation=cv.INTER_AREA))
            ts.append(stamp)
    finally:
        movie.release()
    if len(ts) < 64:
        raise ValueError("Registro demasiado corto")
    return native, np.stack(small), np.array(ts) - ts[0]


def track(v):
    import malla545
    import zonas542

    with (
        patch.object(malla545, "LENGTH", LENGTH),
        patch.object(zonas542, "LENGTH", LENGTH),
    ):
        x, m, raw, desc, xy = malla545.extract(*v)
    return x, m, raw, desc, xy


def sample(seed):
    dst = WORK / "camara" / f"{seed}.npz"
    if dst.exists():
        return seed
    b = bank(seed)
    rows = json.loads((b / f"meta/{seed}.json").read_text())
    assert [(r["case"], r["crf"]) for r in rows] == [
        (c, q) for c in ["llega", "detenida", "nula"] for q in (0, 18, 28)
    ]
    pre = int(np.random.default_rng([seed, 528]).integers(34, 57))
    blocks = []
    meta = []
    pick = np.r_[np.arange(66), SAMPLES[28:] - 7]
    for r in rows:
        path = b / "clips" / (r["key"] + ".mp4")
        assert sha256(path.read_bytes()).hexdigest() == r["sha"]
        v = frames(path, round(r["start"] * 30) - pre, pre + 301)
        x, m, raw, d, xy = track(v)
        ix = SAMPLES - 7
        blocks.append((x[pick], raw[pick], d, xy[ix]))
        meta.append(m)
    # Sin etiquetas de simulación. Las posiciones solo se usan en la auditoría independiente.
    tmp = dst.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez(
            f,
            meta=json.dumps(meta),
            **{
                k: np.asarray(a, "f")
                for k, a in zip(("x", "raw", "desc", "xy"), zip(*blocks))
            },
        )
    tmp.replace(dst)
    return seed


def init():
    import torch

    torch.set_num_threads(1)
    cv.setNumThreads(1)


if __name__ == "__main__":
    (WORK / "camara").mkdir(exist_ok=True, parents=True)
    todo = [s for k in sys.argv[1:] for s in (SETS[k] if k in SETS else [int(k)])]
    start = time.time()
    with ProcessPoolExecutor(int(os.getenv("CPU", "4")), initializer=init) as pool:
        for i, s in enumerate(pool.map(sample, todo)):
            print(i + 1, s, "%.1fs" % (time.time() - start), flush=True)

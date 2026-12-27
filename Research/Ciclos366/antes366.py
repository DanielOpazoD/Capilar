"""Reconstruir los RGB de 362. Extraer tres ventanas sin cambiar el codificador."""

import json
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace
from unittest.mock import patch

import banco354
import cv2 as cv
import factorial362 as f
import numpy as np

from banco366 import OLD, B

ROOT = B / "optica"


class Tap:
    def __init__(self, pipe, key):
        self.pipe = pipe
        self.real = pipe.streams[key]
        self.path = pipe.paths[key].with_suffix(".npy")
        self.acc = np.zeros((3, 256, 144, 3), np.float32)
        self.count = np.zeros(3, int)

    def write(self, buf):
        p = self.pipe
        # 9.125 a <9.875 s. Centros en 9.25, 9.50 y 9.75.
        j = int(np.floor(4 * ((p.index - p.start) / 30 - 9.125)))
        if 0 <= j < 3:
            im = np.frombuffer(buf, np.uint8).reshape(p.h, p.w, 3)
            if im.shape[:2] != (256, 144):
                im = cv.resize(im, (144, 256), interpolation=cv.INTER_AREA)
            self.acc[j] += im[:, :, ::-1]
            self.count[j] += 1
        return self.real.stdin.write(buf)


class Witness(f.Branch):
    def __enter__(self):
        super().__enter__()
        self.streams = {k: SimpleNamespace(stdin=Tap(self, k)) for k in self.paths}
        return self

    def __exit__(self, *exc):
        sinks = [s.stdin for s in self.streams.values()]
        self.streams = {k: s.stdin.real for k, s in self.streams.items()}
        super().__exit__(*exc)
        if exc[0] is None:
            for s in sinks:
                assert np.min(s.count) >= 7
                np.save(s.path, s.acc / s.count.astype("f")[:, None, None, None])


def init():
    banco354.B = f.B = ROOT
    banco354.init()


def recreate(seed):
    with patch.object(f, "Branch", Witness):
        f.create(seed)
    src = json.loads((OLD / f"meta/{seed}.json").read_text())
    new = json.loads((ROOT / f"meta/{seed}.json").read_text())
    assert len(src) == len(new)
    for a, b in zip(src, new, strict=True):
        for k in ("key", "feed", "raw", "latent", "T"):
            assert a[k] == b[k], (seed, k)
        assert (ROOT / "clips" / (a["key"] + ".npy")).is_file()
    return seed


if __name__ == "__main__":
    for sub in ("clips", "meta"):
        (ROOT / sub).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(3, initializer=init) as pool:
        for k in ("factor", "estres"):
            for i in pool.map(recreate, f.SETS[k]):
                print(i, flush=True)

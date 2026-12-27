"""Repetición de la misma luz y cinética con CRF 17 y 28. Solo desarrollo 378."""

import argparse
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import cv2 as cv
import numpy as np
from banco378 import GROUPS, ROOT, renderer

CACHE = ROOT.parents[1] / "ciclos384" / "codec"
RATES = (17, 28)
TIMES = np.arange(38) * 0.25 + 0.5


def sample(x, center, start):
    """Muestrear idénticos parches RGB en los tres flujos de una misma mano."""
    n, _h, w, c = x.shape
    assert c == 3 and n == start + 301 and center.shape == (n, 2)
    dy, dx = np.mgrid[-8:9, -8:9].astype("f")
    grid = np.stack([dx, dy], -1) * (w / 96)
    samples = []
    ts = (np.arange(n) - start) / 30
    windows = [np.arange(15)] + [
        np.where((ts >= s - 0.125) & (ts < s + 0.125))[0] for s in TIMES
    ]
    for win in windows:
        xy = grid[None] + center[win, None, None, :]
        row = np.stack(
            [
                cv.remap(
                    x[i], coords, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
                )
                for i, coords in zip(win, xy, strict=True)
            ]
        )
        samples.append(row.mean(0))
    return np.array(samples, dtype="f")


def decode(path):
    cap = (
        cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        if hasattr(cv, "CAP_PROP_N_THREADS")
        else cv.VideoCapture(str(path))
    )
    if not cap.isOpened():
        cap = cv.VideoCapture(str(path))
    assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS) == 30
    data = []
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            data.append(frame)
    finally:
        cap.release()
    return np.stack(data)[..., ::-1].copy()


def capture(seed):
    import factorial362 as scene

    assert seed in GROUPS["estres"]
    fn = CACHE / f"{seed}.npz"
    if fn.exists():
        with np.load(fn, allow_pickle=False) as a:
            assert a["source"].item() == sha256(Path(__file__).read_bytes()).hexdigest()
        return seed
    streams = []

    class Capture(scene.Branch):
        def __enter__(self):
            super().__enter__()
            assert len(self.streams) == 1
            key, proc = next(iter(self.streams.items()))
            sink = bytearray()
            track = np.zeros((len(self.shift), 2), "f") + [self.x, self.y]
            track[self.start + 1 :] += self.shift[self.start + 1 :] * 1.5 * key[1]
            streams.append(
                (sink, list(self.cmd), track.astype("f"), self.start, self.h, self.w)
            )

            class Tee:
                def write(_, data):
                    sink.extend(data)
                    return proc.stdin.write(data)

                def close(_):
                    return proc.stdin.close()

            class Proxy:
                stdin = Tee()

                def __getattr__(_, attr):
                    return getattr(proc, attr)

            self.streams[key] = Proxy()
            return self

    meta = json.loads((ROOT / f"meta/{seed}.json").read_text())
    assert len(meta) == 2 and [r["case"] for r in meta] == ["llega", "detenida"]
    with TemporaryDirectory(dir=CACHE) as temp:
        folder = Path(temp)
        for d in ("meta", "clips", "fotos"):
            (folder / d).mkdir()
        with patch.object(scene, "B", folder), patch.object(scene, "Branch", Capture):
            scene.create(seed)
        cells = []
        hashes = []
        decoded = []
        frames = []
        replay = json.loads((folder / f"meta/{seed}.json").read_text())
        assert np.array_equal(streams[0][2], streams[1][2])
        for r, actual, (buf, cmd, xy, start, h, w) in zip(
            meta, replay, streams, strict=True
        ):
            assert (
                r["key"] == actual["key"]
                and r["sha"] == actual["sha"]
                and sha256(buf).hexdigest() == r["feed"]
            )
            assert cmd[cmd.index("-pixel_format") + 1] == "rgb24"
            row = []
            digest = []
            pixels = []
            fingerprints = []
            for rate in (None, *RATES):
                if rate is None:
                    frameset = np.frombuffer(buf, np.uint8).reshape(-1, h, w, 3)
                    digest.append(r["feed"])
                else:
                    path = folder / "clips" / (r["key"] + ".mp4")
                    if r["crf"] != rate:
                        path = folder / f"{r['key']}-{rate}.mp4"
                        args = list(cmd[:-1]) + [str(path)]
                        args[args.index("-crf") + 1] = str(rate)
                        subprocess.run(args, input=buf, check=True, timeout=90)
                    digest.append(sha256(path.read_bytes()).hexdigest())
                    frameset = decode(path)
                row.append(sample(frameset, xy, start))
                pixels.append(sha256(frameset).hexdigest())
                fingerprints.append([sha256(f).digest() for f in frameset[-301:]])
            cells.append(row)
            hashes.append(digest)
            decoded.append(pixels)
            frames.append(fingerprints)
        tmp = fn.with_suffix(".tmp.npz")
        np.savez_compressed(
            tmp,
            patches=cells,
            encoded=hashes,
            decoded=decoded,
            changed=(
                np.array(frames[0], dtype="V32") != np.array(frames[1], dtype="V32")
            ).sum(1),
            seed=seed,
            start=start,
            target=meta[0]["T"],
            stop=meta[1]["limit"],
            source=sha256(Path(__file__).read_bytes()).hexdigest(),
        )
        tmp.replace(fn)
    return seed


def init():
    cv.setNumThreads(1)
    renderer()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    opt = parser.parse_args()
    CACHE.mkdir(exist_ok=True, parents=True)
    order = (
        [29804093, 29804001]
        if opt.pilot
        else [s for i in range(20) for s in (29804001 + i, 29804081 + i)]
    )
    with ProcessPoolExecutor(2, initializer=init) as pool:
        for i, seed in enumerate(pool.map(capture, order), 1):
            print(i, seed, flush=True)

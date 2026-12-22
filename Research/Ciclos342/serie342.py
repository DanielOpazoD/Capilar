"""Trabajo local por contenido. Nunca pasar el manifiesto al lector."""

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256

from banco344 import SETS, B


def jobs(tag):
    if tag == "archivo":
        home = B.parent / "ciclos336"
        for r in json.loads((home / "manifiesto.json").read_text()):
            yield home / "clips" / (r["key"] + ".mp4"), r["sha"]
        return
    deadline = time.monotonic() + 3000
    for s in SETS[tag]:
        part = B / f"meta/{s}.json"
        while not part.exists():
            if time.monotonic() > deadline:
                raise TimeoutError(part)
            time.sleep(1)
        for r in json.loads(part.read_text()):
            yield B / "clips" / (r["key"] + ".mp4"), r["sha"]


def init():
    import cv2 as cv
    import torch

    torch.set_num_threads(1)
    cv.setNumThreads(1)


def process(job):
    mode, (path, digest) = job
    assert sha256(path.read_bytes()).hexdigest() == digest
    dst = B / mode / (path.stem + ".json")
    if dst.is_file():
        assert json.loads(dst.read_text())["sha"] == digest
        return
    if mode == "base":
        from lector334r import analyze

        z = analyze(path)
        info = {
            "base": z["334"],
            "side": z["side"],
            "prior": z["244"],
            "route": z["route"],
        }
    elif mode == "fotos":
        import numpy as np

        from optica342 import capture

        info = capture(path)
        if "raw" in info:
            tmp = dst.with_suffix(".tmp.npz")
            np.savez(tmp, **info, sha=digest)
            tmp.replace(dst.with_suffix(".npz"))
            info = {"start": info["start"]}
    else:
        raise ValueError(mode)
    part = dst.with_suffix(".tmp")
    part.write_text(json.dumps(dict(sha=digest, **info), allow_nan=False))
    part.replace(dst)


def main(mode, workers, groups):
    if not __debug__:
        raise ValueError("Habilitar aserciones")
    (B / mode).mkdir(exist_ok=True)
    if mode == "base":
        from base339 import verify

        verify()
    with ProcessPoolExecutor(workers, initializer=init) as pool:
        for tag in groups:
            tasks = []
            for item in jobs(tag):
                tasks.append(pool.submit(process, (mode, item)))
                if len(tasks) % 25 == 0:
                    for t in tasks:
                        if t.done():
                            t.result()
            for i, f in enumerate(as_completed(tasks), 1):
                f.result()
                if i % 25 == 0:
                    print(tag, i, flush=True)
    if mode == "base":
        verify()


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3:])

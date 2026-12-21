"""Procesar solo los MP4 y sus huellas. No se consultan predicciones."""

import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from causal198 import obtener

HOME = Path(__file__).resolve().parents[3] / "build/ciclos198"
BASE = HOME / "transferencia"
OUT = HOME / "registro"


def read(job):
    key, digest = job
    path = BASE / "reto/clips" / (key + ".mp4")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    return obtener(path)


def main():
    assert __debug__
    tasks = [
        (r["key"], r["sha"]) for r in json.loads((BASE / "Manifiesto.json").read_text())
    ]
    assert len(tasks) == len({v[0] for v in tasks}) == 192
    OUT.mkdir(exist_ok=True, parents=True)
    keys = []
    raw = []
    starts = []
    t = time.perf_counter()
    with ProcessPoolExecutor(3) as pool:
        for i, ((k, _), (x, start)) in enumerate(
            zip(tasks, pool.map(read, tasks), strict=True), 1
        ):
            if x is not None:
                assert (
                    x.shape == (39, 150, 4)
                    and np.isfinite(x).all()
                    and np.isfinite(start)
                )
                keys.append(k)
                raw.append(x)
                starts.append(start)
            if i % 24 == 0:
                print(i, len(keys), round(time.perf_counter() - t, 1), flush=True)
    tmp = OUT / "transfer.partial.npz"
    np.savez(tmp, keys=np.asarray(keys), raw=np.stack(raw), start=np.asarray(starts))
    final = OUT / "transfer.npz"
    if final.exists():
        with np.load(final) as a, np.load(tmp) as b:
            for k in ("keys", "raw", "start"):
                np.testing.assert_array_equal(a[k], b[k])
        tmp.unlink()
    else:
        tmp.replace(final)


if __name__ == "__main__":
    main()

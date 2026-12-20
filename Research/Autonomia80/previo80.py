"""Comparador reproducible a partir de MP4. No lee tiempos ni decisiones externas."""

import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np
from lector79 import Lector79

from atlas80 import HOME, cv, extract, torch


@lru_cache
def engine():
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    return Lector79()


def sense(path):
    row = engine().analizar(path)
    x = None
    if row.get("points") is not None and row.get("seg") is not None:
        x = extract(path, row["seg"], row["points"])
    return row, x


def sample(arg):
    path, digest = arg
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    dest = HOME / "raw" / f"{path.stem}.npz"
    if dest.exists():
        with np.load(dest) as d:
            assert d["digest"].item() == digest
        return
    row, x = sense(path)
    e = row["event"]
    event = [e[k] for k in ("t90", "onset", "at")] if e else []
    tmp = dest.with_suffix(".tmp.npz")
    np.savez(
        tmp,
        x=x if x is not None else np.empty(0),
        start=row["seg"]["start"] if x is not None else -1,
        event=event,
        digest=digest,
        reason=str(row["reason79"]),
    )
    tmp.replace(dest)


def rows(group):
    return json.loads((HOME / (group + ".json")).read_text())


if __name__ == "__main__":
    (HOME / "raw").mkdir(exist_ok=True)
    with ProcessPoolExecutor(7) as pool:
        for g in ("examen", "optica", "replica", "luzlenta"):
            while not (HOME / (g + ".json")).is_file():
                time.sleep(2)
            tasks = [
                (HOME / g / "clips" / (r["key"] + ".mp4"), r["sha"]) for r in rows(g)
            ]
            for i, _ in enumerate(pool.map(sample, tasks, chunksize=2), 1):
                if i % 30 == 0:
                    print(g, i, flush=True)

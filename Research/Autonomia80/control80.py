"""Calibración con clips de 79, leídos desde RGB sin heredar ninguna decisión."""

import csv
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from atlas80 import HERE, HOME, observe

ROOT = HOME.parent / "r78"


def sample(r):
    path = ROOT / r["group"] / r["name"] / "clips" / (r["key"] + ".mp4")
    meta = json.loads((path.parents[1] / (r["seed"] + ".json")).read_text())
    assert hashlib.sha256(path.read_bytes()).hexdigest() == next(
        v["sha"] for v in meta if v["key"] == r["key"]
    )
    dest = HOME / "cal" / (r["key"] + ".npz")
    if not dest.exists():
        x, start = observe(path)
        np.savez(
            dest,
            x=x if x is not None else np.empty(0),
            start=start if x is not None else -1,
        )
    return dest


def build():
    (HOME / "cal").mkdir(exist_ok=True)
    rows = [
        r
        for name in ("Comparacion", "Replica")
        for r in csv.DictReader((HERE.parent / "Temporal79" / (name + ".csv")).open())
        if r["name"] in ("examen", "replica")
    ]
    assert len(rows) == 1800
    with ProcessPoolExecutor(4) as pool:
        for i, _ in enumerate(pool.map(sample, rows, chunksize=3), 1):
            if i % 120 == 0:
                print(i, flush=True)
    (HOME / "cal.json").write_text(json.dumps(rows))


if __name__ == "__main__":
    build()

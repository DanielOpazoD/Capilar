"""Bloques independientes para las decisiones posteriores a Capilar 580."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import movimiento580
from observacion576 import WORK
from series576 import make

BLOCKS = {
    "replica": (5820000, 640, "examen"),
    "dificil": (5821000, 640, "adverso"),
    "giros": (5822000, 240, "movimiento"),
}


def generate(name):
    start, n, mode = BLOCKS[name]
    if mode == "movimiento":
        old = movimiento580.ORIGIN
        try:
            movimiento580.ORIGIN = start
            batches = [movimiento580.family(i) for i in range(n)]
        finally:
            movimiento580.ORIGIN = old
    else:
        with ProcessPoolExecutor(4) as pool:
            batches = list(
                pool.map(make, range(start, start + n), [mode] * n, chunksize=8)
            )
    x, rows = zip(*(p for batch in batches for p in batch))
    assert len({row["grupo"] for row in rows}) == n
    full = np.stack(x)
    assert full.shape == (8 * n, 101, 60)
    np.savez(WORK / f"{name}_x.npz", x=full[:, :81], largo=full)
    (WORK / f"{name}_y.json").write_text(json.dumps(rows, allow_nan=False))
    print(name, len(rows), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:] or BLOCKS:
        generate(name)

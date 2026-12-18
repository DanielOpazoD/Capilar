"""Secuencias adicionales para aprender la decisión local, sin entrenar otra vez el rastreador."""

import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

from banco63 import pool_init

import banco67 as b
from banco67 import ROOT, save

N = 352
IDS = range(2406001, 2406001 + N)


def extra(i):
    def config(name, seed):
        return init("camara" if (seed // 4) % 3 == 0 else "ajuste", seed)

    def series(name, seed):
        with patch.object(b, "TRAIN", ("entrena", "verifica")):
            return draw("ajuste", seed)

    init, draw = b.config, b.series
    with (
        patch.object(b, "TRAIN", ("entrena", "verifica", "puente")),
        patch.object(b, "config", config),
        patch.object(b, "series", series),
    ):
        return b.work(("puente", i))


if __name__ == "__main__":
    dst = ROOT / "puente"
    (dst / "clips").mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv("NCPU", "7")), initializer=pool_init) as pool:
        for i, seed in enumerate(pool.map(extra, [s for s in IDS if not (dst / f"{s}.json").exists()])):
            if (i + 1) % 16 == 0:
                print(i + 1, time.monotonic() - start, flush=True)
    rows = sum((json.loads((dst / f"{s}.json").read_text()) for s in IDS), [])
    assert len(rows) == 6 * N == len({r["sha"] for r in rows})
    save(ROOT / "puente.json", rows)

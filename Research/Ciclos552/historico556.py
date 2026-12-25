"""Relectura secundaria de 96 manos archivadas en 544, ajenas al ajuste de 556."""

import os
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import campos552 as c
from matrices552 import prepare

SEEDS = [
    s for start in (31087001, 31088001, 31089001) for s in range(start, start + 32)
]
assert not set(SEEDS) & set(sum(c.SETS.values(), []))


def full(s):
    assert s in SEEDS
    return True


def archive(s):
    assert s in SEEDS
    return c.ROOT / "ciclos540"


def work(s):
    with patch.object(c, "folder", archive), patch("matrices552.full", full):
        c.sample(s)
        prepare(s)
    return s


if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.getenv("CPU", "5")), initializer=c.init) as pool:
        for i, s in enumerate(pool.map(work, SEEDS), 1):
            print(i, s, flush=True)

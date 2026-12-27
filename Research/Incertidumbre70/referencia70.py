"""Calcular a ciegas el resultado de referencia de 67 en las nuevas películas."""

import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import comparar69 as ref
import torch
from banco63 import pool_init

from banco70 import ROOT, SETS, TEST


def init():
    pool_init()
    ref.ROOT = ROOT
    ref.CACHE = ROOT / "anterior"
    ref.SETS.update(SETS)


if __name__ == "__main__":
    init()
    torch.set_num_threads(2)
    nets = [ref.load(i) for i in range(3)]
    with ProcessPoolExecutor(int(os.getenv("NCPU", "12")), initializer=init) as pool:
        for name in sys.argv[1:] or TEST:
            if (ROOT / (name + "-previo.json")).exists():
                continue
            while not (ROOT / name / "clips").exists():
                time.sleep(2)
            start = time.monotonic()
            ref.prior(name, pool, nets)
            print(name, round(time.monotonic() - start, 1), flush=True)

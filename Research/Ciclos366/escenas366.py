"""Reutilizar sin recalibración el simulador previo en manos nuevas."""

import sys
from concurrent.futures import ProcessPoolExecutor

import banco354
import factorial362

from banco366 import SETS, B


def init():
    banco354.B = B
    banco354.SETS = {k: v for k, v in SETS.items() if k != "estres"}
    factorial362.B = B
    factorial362.SETS = SETS
    banco354.init()


if __name__ == "__main__":
    for name in ("clips", "meta", "fotos", "base"):
        (B / name).mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(4, initializer=init) as pool:
        for k in sys.argv[1:]:
            fn = factorial362.create if k == "estres" else banco354.make
            for seed in pool.map(fn, SETS[k]):
                print(k, seed, flush=True)

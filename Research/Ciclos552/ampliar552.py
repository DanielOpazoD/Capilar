"""Priorizar desarrollos largos y control para poder procesar las tomas al terminar su render."""

import os
import time
from concurrent.futures import ProcessPoolExecutor

from campos552 import SETS, WORK, init, sample


def panels():
    for k in ("entrena", "verifica", "ajuste"):
        seeds = SETS[k]
        yield from [s for s in seeds if s < 31074001 or s % 4 == 1]


if __name__ == "__main__":
    (WORK / "camara").mkdir(exist_ok=True, parents=True)
    start = time.time()
    with ProcessPoolExecutor(int(os.getenv("CPU", "5")), initializer=init) as pool:
        for i, s in enumerate(pool.map(sample, panels())):
            print(i + 1, s, round(time.time() - start, 1), flush=True)

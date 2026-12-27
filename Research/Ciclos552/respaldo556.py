"""Entrada independiente para una réplica del corte a dos segundos."""

import os
import time
from concurrent.futures import ProcessPoolExecutor

import campos552 as c
from matrices552 import prepare

NEW = range(31100001, 31100065)
assert not set(NEW) & set(sum(c.SETS.values(), []))
c.TEST["respaldo"] = (NEW.start, len(NEW))
c.SETS["respaldo"] = list(NEW)


def extract(s):
    c.sample(s)
    prepare(s)
    return s


if __name__ == "__main__":
    folder = c.WORK / "respaldo"
    with ProcessPoolExecutor(int(os.getenv("CPU", "4")), initializer=c.init) as pool:
        for i in range(0, len(NEW), 8):
            for _ in range(320):
                rows = (folder / "render.log").read_text().splitlines()
                if len(rows) >= i + 8:
                    assert int(rows[i + 7]) == NEW[i + 7]
                    break
                time.sleep(5)
            for s in pool.map(extract, NEW[i : i + 8]):
                print(s, flush=True)

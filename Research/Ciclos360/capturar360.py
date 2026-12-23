"""Extraer sin etiquetas a partir de cada MP4. Huellas y cachés separados por archivo."""

import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import capturar354
import serie342
from lector358r import verify

from banco360 import SETS, B


def init():
    capturar354.B = B
    capturar354.init()


if __name__ == "__main__":
    verify()
    serie342.B = B
    serie342.SETS = SETS
    with ProcessPoolExecutor(int(sys.argv[1]), initializer=init) as pool:
        for k in sys.argv[2:]:
            jobs = []
            for item in serie342.jobs(k):
                for mode in ("base", "fotos"):
                    jobs.append(pool.submit(capturar354.process, (mode, item)))
            for i, f in enumerate(as_completed(jobs), 1):
                f.result()
                if i % 64 == 0:
                    print(k, i, flush=True)
    verify()

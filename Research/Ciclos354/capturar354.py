"""Captura y referencia ciegas. Se usa el lector 334R original para cada video."""

import sys
from functools import lru_cache
from unittest.mock import patch

import serie342

from banco354 import SETS, B


def init():
    serie342.B = B
    serie342.init()


def process(task):
    mode, _ = task
    if mode == "base":
        import local142

        # Distintas generaciones piden hasta ocho veces el mismo registro.
        # Caché estrictamente limitada a esta película.
        with patch.object(
            local142, "registered", lru_cache(maxsize=1)(local142.registered)
        ):
            return serie342.process(task)
    return serie342.process(task)


if __name__ == "__main__":
    serie342.B = B
    serie342.SETS = SETS
    # Los procesos de macOS se inician con spawn. Fijar el destino en cada proceso.
    from concurrent.futures import ProcessPoolExecutor, as_completed

    from lector352 import verify

    verify()
    mode = sys.argv[1]
    with ProcessPoolExecutor(int(sys.argv[2]), initializer=init) as pool:
        for tag in sys.argv[3:]:
            assert tag in SETS
            futures = []
            for j, job in enumerate(serie342.jobs(tag), 1):
                futures.append(pool.submit(process, (mode, job)))
                if j % 35 == 0:
                    for f in futures:
                        if f.done():
                            f.result()
            for j, f in enumerate(as_completed(futures), 1):
                f.result()
                if j % 35 == 0:
                    print(tag, j, flush=True)
            print("completo", tag, j, flush=True)
    verify()

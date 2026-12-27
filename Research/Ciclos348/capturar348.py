"""Captura y referencia ciegas. Se usa el lector 334R original para cada video."""

import sys

import serie342

from banco348 import SETS, B


def init():
    serie342.B = B
    serie342.init()


if __name__ == "__main__":
    serie342.B = B
    serie342.SETS = SETS
    # Los procesos de macOS se inician con spawn. Fijar el destino en cada proceso.
    from concurrent.futures import ProcessPoolExecutor, as_completed

    from lector346 import verify

    verify()
    mode = sys.argv[1]
    with ProcessPoolExecutor(int(sys.argv[2]), initializer=init) as pool:
        for tag in sys.argv[3:]:
            assert tag in SETS
            futures = []
            for j, job in enumerate(serie342.jobs(tag), 1):
                futures.append(pool.submit(serie342.process, (mode, job)))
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

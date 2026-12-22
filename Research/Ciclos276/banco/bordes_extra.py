"""Seguimiento anatómico independiente cuando cada perfil está disponible."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import sleep

import explorar168 as e

e.CACHE = Path(__file__).resolve().parents[3] / "build/ciclos276/confirmacion/banco"


def single():
    import torch

    torch.set_num_interop_threads(1)
    torch.set_num_threads(1)


if __name__ == "__main__":
    with ProcessPoolExecutor(1, initializer=single) as pool:
        while True:
            pending = list(e.jobs())
            if not pending:
                if len(list((e.CACHE / "bordes").glob("*/*.json"))) == 384:
                    break
                sleep(4)
                continue
            print(len(pending), flush=True)
            assert sum(pool.map(e.test, pending)) == len(pending)

"""Seguimiento anatómico independiente cuando cada perfil está disponible."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import sleep

import explorar168 as e

e.CACHE = Path(__file__).resolve().parents[3] / "build/ciclos186/banco"
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        while True:
            pending = list(e.jobs())
            if not pending:
                if len(list((e.CACHE / "bordes").glob("*/*.json"))) == 1920:
                    break
                sleep(4)
                continue
            print(len(pending), flush=True)
            assert sum(pool.map(e.test, pending)) == len(pending)

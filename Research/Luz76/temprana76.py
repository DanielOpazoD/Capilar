"""Repetir las pruebas de iluminación de 75 con las nuevas películas."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor

from bancos76 import HOME, NEW  # isort: skip
import luces75 as light

light.HOME = HOME
light.ROOT = HOME / "temprana"
light.NEW = NEW

if __name__ == "__main__":
    g = sys.argv[1]
    assert g in NEW
    light.verify()
    light.ROOT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(os.environ["WORKERS"])) as pool:
        for i, _ in enumerate(
            pool.map(light.run, [a for a in light.tasks() if a[0] == g]), 1
        ):
            if i % 20 == 0:
                print(i, flush=True)

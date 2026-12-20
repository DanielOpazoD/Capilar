"""Réplica independiente con el diseño de 82B y otras 96 manos."""

from concurrent.futures import ProcessPoolExecutor
from replica import banco
import capturar82
from banco83 import HOME

NAME = "lentos83"
SEEDS = range(3740001, 3740097)


def init():
    banco.SEEDS = SEEDS
    banco.NAME = NAME
    banco.b.ROOT = HOME
    capturar82.HOME = HOME
    banco.init()


if __name__ == "__main__":
    (HOME / NAME / "clips").mkdir(parents=True)
    with ProcessPoolExecutor(7, initializer=init) as pool:
        for s in pool.map(banco.run, SEEDS):
            print(s, flush=True)

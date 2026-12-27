"""Manos nuevas con el protocolo de 354 y un banco factorial independiente."""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import banco354 as old

HERE = Path(__file__).resolve().parent
B = HERE.parents[1] / "build/ciclos360"
SETS = {
    "examen": range(28501001, 28501031),
    "replica": range(28502001, 28502031),
    "factor": range(28503001, 28503013),
    "estres": range(28504001, 28504151),
}


def init():
    old.B = B
    old.SETS = {k: v for k, v in SETS.items() if k in ("examen", "replica")}
    old.init()


def make(seed):
    if seed in SETS["factor"] or seed in SETS["estres"]:
        from factorial362 import create

        return create(seed)
    return old.make(seed)


def main(tags):
    for folder in ("meta", "clips", "base", "fotos"):
        (B / folder).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(5, initializer=init) as pool:
        for tag in tags:
            for i, s in enumerate(pool.map(make, SETS[tag]), 1):
                print(tag, i, s, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])

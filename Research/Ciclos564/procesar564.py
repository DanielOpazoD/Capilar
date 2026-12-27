"""Extraer una secuencia por archivo sin utilizar desenlaces ni figuras de los gemelos."""

import sys
from concurrent.futures import ProcessPoolExecutor

import paneles558 as panels
from lotes564 import TEST, WORK

# Solo este proceso usa los bancos nuevos, con espacio de trabajo propio.
panels.WORK = WORK
panels.BANK.update(TEST)
import camara558 as cam
import optica559
import densidad561

for key in TEST:
    seq = list(panels.seeds(key))
    assert not set(seq) & set(sum(densidad561.ALL.values(), []))
    cam.GROUPS[key] = seq
    densidad561.ALL[key] = seq


def process(s):
    cam.run(s)
    optica559.make(s)
    densidad561.measure(s)
    return s


if __name__ == "__main__":
    for part in ["camara", "fondo", "local", "observado"]:
        (WORK / part).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4, initializer=cam.start) as pool:
        for k in sys.argv[1:]:
            for s in pool.map(process, panels.seeds(k)):
                print(k, s, flush=True)

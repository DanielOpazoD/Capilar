"""Ayuda opcional de CPU tras la publicación de los manifiestos."""

import argparse
from concurrent.futures import ProcessPoolExecutor

import apoyo210

from frontera218 import ROOT, init

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("parte", type=int, choices=(0, 1))
    args = p.parse_args()
    apoyo210.ROOT = ROOT
    with ProcessPoolExecutor(2, initializer=init) as pool:
        for g in ("fuerte", "fina"):
            added = 0
            for j, n in enumerate(
                pool.map(apoyo210.render, apoyo210.tasks(g, args.parte)), 1
            ):
                added += n
                if j % 8 == 0:
                    print(g, j, added, flush=True)
            print("fin", g, added, flush=True)

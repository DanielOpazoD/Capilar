"""Referencia de reconstrucción del examen. Mantener fuera de todo entrenamiento y selección."""

import json
from concurrent.futures import ProcessPoolExecutor
from time import sleep

import numpy as np

import latente83
from peliculas83 import ROOT, SETS, base, configure

TARGET = ROOT / "referencia.npz"


def init():
    # La configuración se modifica solo dentro de los trabajadores de evaluación.
    configure()
    latente83.GROUPS = tuple(SETS)
    base.sim.pool_init()


def main():
    if not __debug__:
        raise ValueError("No usar -O")
    files = []
    for group in (*SETS, "desafio"):
        rows = json.loads((ROOT / f"{group}.json").read_text())
        files.extend(ROOT / "raw" / (r["key"] + ".npz") for r in rows)
    assert len(set(files)) == len(files) == 1104
    while not all(p.is_file() for p in files):
        sleep(2)
    hands = [(g, s) for g, seeds in SETS.items() for s in seeds]
    with ProcessPoolExecutor(3, initializer=init) as pool:
        result = list(pool.map(latente83.export_hand, hands))
    keys, d, valid, _ = (np.concatenate(x) for x in zip(*result))
    assert keys.tolist() == [p.stem for p in files[:960]]
    assert d.shape == (960, 38) and d.dtype == np.float32
    assert np.isfinite(d).all() and not d[~valid].any()
    tmp = TARGET.with_suffix(".tmp.npz")
    np.savez(tmp, keys=keys, d=d)
    tmp.replace(TARGET)
    print("Referencia publicada", keys.shape, d.shape, d.dtype)


if __name__ == "__main__":
    main()

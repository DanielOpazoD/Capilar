"""Preparar por contenido las trayectorias 316 para 323. No calcula ni abre desenlaces."""

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import archivo311
import numpy as np
from extraer314 import FRESH, init, run, want

BUILD = Path(__file__).resolve().parents[2] / "build/ciclos318"


def fresh(name):
    if name not in FRESH:
        raise ValueError(name)
    origin = archivo311.CACHE
    try:
        archivo311.CACHE = BUILD
        a, raw, path = archivo311.inputs_for(name)
    finally:
        archivo311.CACHE = origin
    rows = json.loads(path.with_suffix(".json").read_text())
    items = sorted((r["index"], r["key"]) for r in rows if r["index"] is not None)
    assert [i for i, _ in items] == list(range(len(raw)))
    paths = [BUILD / name / "reto/clips" / (key + ".mp4") for _, key in items]
    return a, paths, raw, rows


if __name__ == "__main__":
    init()
    with ProcessPoolExecutor(3, initializer=init) as pool:
        for group in sys.argv[1:] or FRESH:
            end = time.monotonic() + 3600
            while not all(
                (BUILD / "lectura" / group / "entradas" / ("Aestres." + ext)).exists()
                for ext in ["json", "npz"]
            ):
                if time.monotonic() > end:
                    raise TimeoutError(group)
                time.sleep(5)
            a, paths, _, _ = fresh(group)
            jobs = [paths[i] for i in np.flatnonzero(want(a))]
            list(pool.map(run, jobs))
            print("Perfiles listos", group, flush=True)

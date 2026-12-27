"""Preparar por contenido las trayectorias 316 para 335. No calcula ni abre desenlaces."""

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import archivo311
import extraer314
import numpy as np

FRESH = ("frontera",)

BUILD = Path(__file__).resolve().parents[2] / "build/ciclos330"
TRACKS = BUILD / "seguimiento" / extraer314.TOKEN


def cache():
    # Mantener las nuevas trayectorias fuera del archivo de la campaña 312.
    TRACKS.mkdir(exist_ok=True, parents=True)
    extraer314.TRACKS = TRACKS


def init():
    extraer314.init()
    cache()


def fresh(name):
    if name not in FRESH:
        raise ValueError(name)
    cache()
    origin = archivo311.CACHE
    try:
        archivo311.CACHE = BUILD
        a, raw, path = archivo311.inputs_for(name)
    finally:
        archivo311.CACHE = origin
    rows = json.loads(path.with_suffix(".json").read_text())
    assert len(rows) == len({r["key"] for r in rows}) == 768
    assert not set(a).intersection(("T", "key", "seed", "slot", "target", "ceiling"))
    assert len(a["profile"]) == len(raw)
    items = sorted((r["index"], r["key"]) for r in rows if r["index"] is not None)
    assert [i for i, _ in items] == list(range(len(raw)))
    paths = [BUILD / name / "reto/clips" / (key + ".mp4") for _, key in items]
    return a, paths, raw, rows


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    init()
    with ProcessPoolExecutor(2, initializer=init) as pool:
        for group in sys.argv[1:] or FRESH:
            end = time.monotonic() + 3600
            while not all(
                (BUILD / "lectura" / group / "entradas" / ("Aestres." + ext)).exists()
                for ext in ["json", "npz"]
            ):
                if time.monotonic() > end:
                    raise TimeoutError(group)
                time.sleep(5)
            tic = time.time()
            a, paths, _, _ = fresh(group)
            jobs = [paths[i] for i in np.flatnonzero(extraer314.want(a))]
            records = list(pool.map(extraer314.run, jobs))
            assert all(p.parent == TRACKS and p.is_file() for p in records)
            assert all(
                extraer314.dst(q) == p for q, p in zip(jobs, records, strict=True)
            )
            metadata = {
                "seconds": time.time() - tic,
                "trajectories": len(jobs),
                "clockStart": tic,
                "token": extraer314.TOKEN,
            }
            marker = BUILD / group / "trayectorias335.json"
            if not marker.exists():
                marker.write_text(json.dumps(metadata, indent=2) + "\n")
            print("Perfiles listos", group, len(jobs), flush=True)

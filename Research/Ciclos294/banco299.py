"""Tres bancos factoriales nuevos de 96 manos. El lector se ejecuta en otro proceso."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import generar168 as g

ROOT = Path(__file__).resolve().parents[2] / "build/ciclos294"
ARMS = {"examen": 24100001, "confirmacion": 24200001, "frontera": 24300001}


standard_design = g.design


def design(seed):
    camera, tissue, _, target = standard_design(seed)
    if seed >= ARMS["frontera"]:
        target = 7.5 + (target - 6) / 2
    # La exposición del simulador queda fija en todos los brazos.
    return camera, tissue, 1.0, target


def init(name):
    start = ARMS[name]
    g.ROOT = ROOT / name
    g.FOLDER = g.ROOT / "reto"
    g.SEEDS = range(start, start + 96)
    g.design = design
    g.setup()
    g.base.init()
    import capturar82

    assert g.base.sim.ROOT == capturar82.HOME == g.ROOT


def make(name, n):
    for d in ("reto/clips", "raw", "audit"):
        (ROOT / name / d).mkdir(parents=True, exist_ok=True)
    lo = ARMS[name]
    with ProcessPoolExecutor(n, initializer=init, initargs=(name,)) as pool:
        jobs = [pool.submit(g.work, s) for s in range(lo, lo + 96)]
        for i, task in enumerate(as_completed(jobs), 1):
            s = task.result()
            if i % 8 == 0 or i == 1:
                print(name, i, s, flush=True)
    rows = [
        r
        for s in range(lo, lo + 96)
        for r in json.loads((ROOT / name / "reto" / f"{s}.json").read_text())
    ]
    assert len(rows) == len({r["key"] for r in rows}) == 768
    assert sum(r["T"] is None for r in rows) == 384
    assert all(r["T"] is None or 6 <= r["T"] < 8.5 for r in rows)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=8, choices=range(1, 13))
    args = p.parse_args()
    for name in ARMS:
        make(name, args.workers)

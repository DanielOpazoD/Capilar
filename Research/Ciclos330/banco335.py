"""Frontera de 7,5 a menos de 8,5 segundos en 96 manos nuevas. El lector se ejecuta en otro proceso."""

import argparse
import csv
import json
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import generar168 as g
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "build/ciclos330"
ARMS = {"frontera": 27700001}


standard_design = g.design
standard_schedule = g.base.schedule
MOMENTS = (0.10, 0.50, 1.10)


def schedule(seed):
    # Mismo slot que en generar168.design. Dentro de cada banda se reparten
    # las tres intensidades entre los tres momentos y se rota la asignación.
    i = seed - g.SEEDS.start
    slot = int(np.random.default_rng([126521, i // 12]).permutation(12)[i % 12])
    index = (slot // 4 + slot % 4 + i // 48 + (i % 48) // 12) % 3
    return dict(standard_schedule(seed), cameraStart=MOMENTS[index])


def check_seeds():
    seeds = {s for lo in ARMS.values() for s in range(lo, lo + 96)}
    assert len(seeds) == 96
    previous = Path(__file__).resolve().parents[1]
    for table in (
        "Ciclos324/Tomas329.csv",
        "Ciclos318/PilotoRGB.csv",
        "Ciclos318/RGB319.csv",
        "Ciclos318/Centro318.csv",
    ):
        with (previous / table).open() as f:
            assert not seeds.intersection(int(r["seed"]) for r in csv.DictReader(f))


def design(seed):
    camera, tissue, _, target = standard_design(seed)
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
    g.base.schedule = schedule
    g.base.init()
    import capturar82

    assert g.base.sim.ROOT == capturar82.HOME == g.ROOT


def make(name, n):
    for d in ("reto/clips", "raw", "audit"):
        (ROOT / name / d).mkdir(parents=True, exist_ok=True)
    lo = ARMS[name]
    started = time.time()
    milestones = {}
    with ProcessPoolExecutor(n, initializer=init, initargs=(name,)) as pool:
        jobs = [pool.submit(g.work, s) for s in range(lo, lo + 96)]
        for i, task in enumerate(as_completed(jobs), 1):
            s = task.result()
            milestones[s] = time.time() - started
            if i % 8 == 0 or i == 1:
                print(name, i, s, round(milestones[s], 1), flush=True)
    rows = [
        r
        for s in range(lo, lo + 96)
        for r in json.loads((ROOT / name / "reto" / f"{s}.json").read_text())
    ]
    assert len(rows) == len({r["key"] for r in rows}) == 768
    assert sum(r["T"] is None for r in rows) == 384
    lower, width = 7.5, 0.25
    strata = Counter()
    for r in rows[::8]:
        band = int((r["T"] - lower) / width)
        moment = r["schedule90"]["cameraStart"]
        assert r["exposure81"] == 1.0 and moment in MOMENTS and 0 <= band < 4
        strata[r["camera81"], r["tissue81"] > 1, band, moment] += 1
    assert len(strata) == 48 and set(strata.values()) == {2}
    timing = ROOT / name / "generacion335.json"
    if not timing.exists():
        timing.write_text(
            json.dumps(
                {
                    "startUTC": started,
                    "elapsed": time.time() - started,
                    "workers": n,
                    "secondsToHand": milestones,
                },
                indent=2,
            )
            + "\n"
        )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=5, choices=range(1, 13))
    args = p.parse_args()
    check_seeds()
    for name in ARMS:
        make(name, args.workers)

"""Factorial 120, misma familia de perturbaciones que 90 en manos inéditas."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time import monotonic

import estres90 as base
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "build" / "ciclos120" / "estres"
FOLDER = ROOT / "reto"
SEEDS = range(5700001, 5700097)


def design(seed):
    assert seed in SEEDS
    i = seed - SEEDS.start
    camera = ("examen", "replica")[(i // 24) % 2]
    augmented = i % 24 >= 12
    slot = int(np.random.default_rng([120521, i // 12]).permutation(12)[i % 12])
    a, b = base.BANDS[slot % 4]
    rng = np.random.default_rng([120111, seed])
    target = float(a + (b - a) * (slot // 4 + rng.uniform()) / 3.0)
    if i % 48 < 12 and slot == 0:
        target = 1.30
    if i % 48 >= 36 and slot == 11:
        target = 9.50
    tissue = (2.0, 3.25, 4.5)[slot // 4] if augmented else 1.0
    exposure = float(rng.choice([0.88, 1.16, 1.48, 1.8, 2.1])) if augmented else 1.0
    return camera, tissue, exposure, target


def setup():
    base.ROOT = ROOT
    base.FOLDER = FOLDER
    base.SEEDS = SEEDS
    base.design = design


def init():
    setup()
    base.init()
    import capturar82

    assert base.sim.ROOT == capturar82.HOME == ROOT and ROOT.parent.name == "ciclos120"


def work(seed):
    assert base.generate(seed) == seed
    from auditar90 import check

    batch, report = check(seed)
    assert len(batch) == 8
    base.atomic(ROOT / "audit" / f"{seed}.json", report)
    return seed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4, choices=range(1, 10))
    parser.add_argument("--inicio", type=int, default=0)
    parser.add_argument("--fin", type=int, default=len(SEEDS))
    parser.add_argument("--sellar", action="store_true")
    args = parser.parse_args()
    if not 0 <= args.inicio < args.fin <= len(SEEDS):
        parser.error("Rango de manos inválido")
    if not __debug__:
        raise RuntimeError("No usar -O")
    for path in (FOLDER / "clips", ROOT / "raw", ROOT / "audit"):
        path.mkdir(parents=True, exist_ok=True)
        assert path.resolve().is_relative_to(ROOT.resolve())
    t0 = monotonic()
    with ProcessPoolExecutor(args.workers, initializer=init) as pool:
        tasks = [pool.submit(work, s) for s in SEEDS[args.inicio : args.fin]]
        for i, job in enumerate(as_completed(tasks), 1):
            seed = job.result()
            print("raw", i, seed, round(monotonic() - t0, 1), flush=True)
    from cierre120 import seal

    if args.sellar or (args.inicio == 0 and args.fin == len(SEEDS)):
        seal(args.workers)


if __name__ == "__main__":
    main()

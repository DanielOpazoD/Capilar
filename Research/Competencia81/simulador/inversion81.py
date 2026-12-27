"""Reto independiente de inversión tisular. No usar para entrenamiento."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from time import monotonic

import numpy as np

from banco81 import ROOT, SAVE, banco, init

SEEDS = range(3662001, 3662025)
GROUP = "inversion"
HOME = ROOT / GROUP


def condition(seed, j):
    idx = seed - SEEDS.start
    slot = int(np.random.default_rng([81, 321, idx // 12]).permutation(12)[idx % 12])
    cam = "examen" if idx < 12 else "replica"
    tissue = 1.0 if j in (0, 2) else (2.0, 3.25, 4.5)[slot % 3]
    exposure = (0.88, 1.16, 1.8, 2.1)[slot // 3]
    return cam, tissue, exposure


def series(group, seed):
    assert group == GROUP
    for j, (r, h, stage, amp) in enumerate(banco.series(condition(seed, 0)[0], seed)):
        _, tissue, exposure = condition(seed, j)
        yield dict(r, tissue81=tissue, exposure81=exposure), h, stage, amp


def publish(file, rows):
    if file.stem.isdecimal():
        seed = int(file.stem)
        assert seed in SEEDS and len(rows) == 6
        for j, r in enumerate(rows):
            cam, tissue, exposure = condition(seed, j)
            r.update(camera81=cam, tissue81=tissue, exposure81=exposure)
            assert seed == r["seed"] and (r["T"] is not None) == (j in (0, 2)) == (
                tissue == 1
            )
            path = HOME / "clips" / (r["key"] + ".mp4")
            assert sha256(path.read_bytes()).hexdigest() == r["sha"]
        assert len({r["exposure81"] for r in rows}) == 1
    part = file.with_suffix(".part")
    SAVE(part, rows)
    part.replace(file)


def setup():
    init()
    banco.sim.series = series
    banco.sim.save = publish


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("No usar -O")
    (HOME / "clips").mkdir(parents=True, exist_ok=False)
    tic = monotonic()
    with ProcessPoolExecutor(2, initializer=setup) as pool:
        rows = []
        for seed in pool.map(banco.sim.work, [(GROUP, s) for s in SEEDS]):
            rows.extend(json.loads((HOME / f"{seed}.json").read_text()))
            print(seed, len(rows), round(monotonic() - tic, 1), flush=True)
    assert (
        len({r["sha"] for r in rows})
        == len({r["key"] for r in rows})
        == len(rows)
        == 144
    )
    publish(ROOT / "inversion.json", rows)

"""Parejas de recuperación y detención con dos duraciones por mano."""

import hashlib
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import estres90 as core
import numpy as np

ROOT = Path(__file__).resolve().parents[3] / "build/ciclos192/continuo"
SEEDS = range(10100001, 10100145)
FOLDER = ROOT / "reto"


def plan(seed):
    assert seed in SEEDS
    i = seed - SEEDS.start
    slot = i % 16
    arm = slot % 4
    camera = ("examen", "replica")[slot // 8]
    plus = (slot // 4) % 2
    rng = np.random.default_rng([19231, seed])
    strength = (2.0, 3.25, 4.5)[(i // 16 + arm) % 3] if plus else 1.0
    expo = float(rng.choice([0.88, 1.16, 1.48, 1.8, 2.1])) if plus else 1.0
    # Una muestra continua por estrato en cada una de las 16 celdas.
    dates = []
    for group, (lo, hi) in enumerate([(6, 8), (4, 9)]):
        pos = np.random.default_rng([19232, slot, group]).permutation(9)[i // 16]
        dates.append(float(lo + (hi - lo) * (pos + rng.uniform()) / 9))
    return camera, strength, expo, arm, dates


def design(seed):
    cam, a, e, _, ts = plan(seed)
    return cam, a, e, ts[0]


def series(group, seed):
    _cam, _a, _e, arm, ts = plan(seed)
    same = list(core.series(group, seed))[:2]
    for g, target in enumerate(ts):
        for j, (r, h, stage, amp) in enumerate(same):
            key = hashlib.sha256(
                f"capilar/continuo192/{seed}/{g}/{j}".encode()
            ).hexdigest()[:24]
            yield (
                dict(r, key=key, arm90=arm, virtual=target, goal=None if j else target),
                h,
                stage,
                amp,
            )


def publish(path, rows):
    seed = int(path.stem)
    camera, a, e, arm, ts = plan(seed)
    assert len(rows) == 4
    for j, r in enumerate(rows):
        assert r["T"] == (ts[j // 2] if j % 2 == 0 else None)
        r.update(
            camera81=camera,
            tissue81=a,
            exposure81=e,
            arm90=core.ARMS[arm],
            group=j // 2,
            paired82=rows[j ^ 1]["key"],
            slot=j,
        )
    core.atomic(path, rows)


def init():
    core.ROOT = ROOT
    core.FOLDER = FOLDER
    core.SEEDS = SEEDS
    core.design = design
    core.init()
    core.sim.series = series
    core.sim.save = publish


def work(seed):
    import capturar82

    file = FOLDER / f"{seed}.json"
    if not file.exists():
        assert core.sim.work(("reto", seed)) == seed
    rows = core.read(file)
    for r in rows:
        path = FOLDER / "clips" / (r["key"] + ".mp4")
        capturar82.process((path, r["sha"]))
    return seed


def main():
    assert __debug__
    for p in (FOLDER / "clips", ROOT / "raw"):
        p.mkdir(exist_ok=True, parents=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv("WORKERS", "6")), initializer=init) as pool:
        jobs = [pool.submit(work, s) for s in SEEDS]
        try:
            for i, job in enumerate(as_completed(jobs), 1):
                print(i, job.result(), round(time.monotonic() - start, 1), flush=True)
        except BaseException:
            for job in jobs:
                job.cancel()
            raise


if __name__ == "__main__":
    main()

"""Transferencia entre cinéticas en vídeos de la misma cámara, tejido y perturbación."""

import hashlib
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import banco61
import banco67
import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr


from generar import core

ROOT = Path(__file__).resolve().parents[2] / "build" / "ciclos198" / "transferencia"
HERE = Path(__file__).resolve().parent
SEEDS = range(10601001, 10601049)
FOLDER = ROOT / "reto"
NAMES = ("lognormal", "gompertz")


def plan(seed):
    assert seed in SEEDS
    i = seed - SEEDS.start
    cell = i % 16
    u = np.random.default_rng([20341, seed])
    cam = ("examen", "replica")[cell // 8]
    arm = cell % 4
    plus = (cell // 4) % 2
    augmented = (i // 16 + arm) % 3
    amp = (2.0, 3.25, 4.5)[augmented] if plus else 1.0
    exposure = float(u.choice([0.88, 1.16, 1.48, 1.8, 2.1])) if plus else 1.0
    third = np.random.default_rng([20342, cell]).permutation(3)[i // 16]
    sub = np.random.default_rng([20343, third]).permutation(16)[cell]
    target = float(4 + 5 * (third * 16 + sub + u.uniform()) / 48)
    shape = [float(u.uniform(0.36, 0.95)), float(u.uniform(0.4, 1.7))]
    return cam, amp, exposure, arm, target, shape


def design(seed):
    cam, a, e, _, t, _ = plan(seed)
    return cam, a, e, t


def series(group, seed):
    *_, arm, target, shape = plan(seed)
    shared = list(core.series(group, seed))[:2]
    for g, name in enumerate(NAMES):
        for j, (r, h, stage, amp) in enumerate(shared):
            key = hashlib.sha256(
                f"capilar/transferencia203/{seed}/{g}/{j}".encode()
            ).hexdigest()[:24]
            yield (
                dict(
                    r,
                    key=key,
                    arm90=arm,
                    law61=name,
                    shape203=shape[g],
                    virtual=target,
                    goal=target if not j else None,
                ),
                h,
                stage,
                amp,
            )


def field(h, r, t):
    name = r["law61"]
    if name not in NAMES:
        return banco61.field(h, r, t)
    _, ix, w, _, _ = banco61.original(h, r, t)
    weights = np.bincount(ix, weights=w, minlength=13)
    delay = r["delay54"] * np.arange(13) / 12
    shape = r["shape203"]

    def deficit(s, scale):
        v = np.maximum(0.0, np.asarray(s)[..., None] - delay) / scale
        if name == "lognormal":
            return ndtr(-np.log(np.maximum(v, 1e-30)) / shape)
        return np.exp(-np.expm1(np.minimum(v, 12)) * shape)

    goal = r["goal"]
    assert goal == r["virtual"]
    scale = brentq(
        lambda scale: float(deficit(goal, scale) @ weights) - 0.1, 0.001, 60.0
    )
    assert abs(deficit(goal, scale) @ weights - 0.1) < 1e-8
    y = deficit(t, scale)
    d = y @ weights
    assert np.isfinite(y).all() and np.all(np.diff(d) < 1e-7)
    return y, ix, w, d, goal


def publish(path, rows):
    seed = int(path.stem)
    cam, a, e, arm, target, shape = plan(seed)
    assert len(rows) == 4
    for j, r in enumerate(rows):
        assert r["law"] == NAMES[j // 2] and r["T"] == (target if not j % 2 else None)
        r.update(
            camera81=cam,
            tissue81=a,
            exposure81=e,
            arm90=core.ARMS[arm],
            group=j // 2,
            shape=shape[j // 2],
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
    banco67.field = field


def work(seed):
    f = FOLDER / f"{seed}.json"
    if not f.exists():
        assert core.sim.work(("reto", seed)) == seed
    rows = core.read(f)
    for r in rows:
        assert core.digest(FOLDER / "clips" / (r["key"] + ".mp4")) == r["sha"]
    return seed


def main():
    assert __debug__
    (FOLDER / "clips").mkdir(exist_ok=True, parents=True)
    start = time.monotonic()
    with ProcessPoolExecutor(
        int(os.environ.get("WORKERS", "3")), initializer=init
    ) as pool:
        jobs = [pool.submit(work, s) for s in SEEDS]
        try:
            for i, job in enumerate(as_completed(jobs), 1):
                print(i, job.result(), round(time.monotonic() - start, 1), flush=True)
        except BaseException:
            for job in jobs:
                job.cancel()
            raise
    rows = [r for s in SEEDS for r in core.read(FOLDER / f"{s}.json")]
    core.atomic(ROOT / "Manifiesto.json", rows)


if __name__ == "__main__":
    main()

"""Repetición emparejada con tres codificaciones y 32 manos independientes."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time import monotonic

import compartir210
import frontera210 as prior
import numpy as np

ROOT = Path(__file__).resolve().parents[3] / "build/ciclos216"
SEEDS = range(12000001, 12000033)
GROUPS = prior.GROUPS
base = prior.base


def design(seed):
    assert seed in SEEDS
    i = seed - SEEDS.start
    cell = i % 16
    camera = ("examen", "replica")[cell // 8]
    tissue = 3.25 if (cell // 4) % 2 else 1.0
    half = int(np.random.default_rng([2181, cell]).permutation(2)[i // 16])
    j = int(np.random.default_rng([2182, half]).permutation(16)[cell])
    t = float(
        1 + 7 * (half * 16 + j + np.random.default_rng([2183, seed]).uniform()) / 32
    )
    return camera, tissue, 1.0, t


def init():
    prior.ROOT = compartir210.ROOT = ROOT
    prior.SEEDS = SEEDS
    base.design = design
    prior.init()


def manifests():
    rows = [
        row
        for seed in SEEDS
        for row in base.core.read(ROOT / "frontera/reto" / f"{seed}.json")
    ]
    assert len(rows) == len({r["key"] for r in rows}) == 128
    paths = {}
    for group, crf in GROUPS.items():
        files = []
        entries = []
        for row in rows:
            key = row["key"]
            f = ROOT / group / "reto/clips" / (key + ".mp4")
            label, rgb = (
                (ROOT / "frontera/rgb" / (key + ".sha256"))
                .read_text()
                .strip()
                .split("=")
            )
            assert label == "SHA256" and len(bytes.fromhex(rgb)) == 32
            digest = base.core.digest(f)
            if not crf or crf == row["crf"]:
                assert digest == row["sha"]
            entries.append(dict(row, crf=crf or row["crf"], rgbSHA=rgb, sha=digest))
            files.append(f)
        base.core.atomic(ROOT / group / "Manifiesto.json", entries)
        paths[group] = files
    return paths


def run():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    timer = monotonic()
    for group in GROUPS:
        for sub in ("registro", "reto/clips"):
            (ROOT / group / sub).mkdir(parents=True, exist_ok=True)
    (ROOT / "frontera/rgb").mkdir(exist_ok=True)
    compartir210.ROOT = ROOT
    with ProcessPoolExecutor(3, initializer=init) as pool:
        jobs = [pool.submit(prior.render, s) for s in SEEDS]
        try:
            for n, w in enumerate(as_completed(jobs), 1):
                print(
                    "escena", n, w.result(), round(monotonic() - timer, 1), flush=True
                )
        except BaseException:
            for task in jobs:
                task.cancel()
            raise
        for group, paths in manifests().items():
            if group == "fina":
                print("copias", compartir210.share(), flush=True)
            for i, key in enumerate(pool.map(prior.register, paths), 1):
                if i % 8 == 0:
                    print(group, i, key, round(monotonic() - timer, 1), flush=True)


if __name__ == "__main__":
    run()

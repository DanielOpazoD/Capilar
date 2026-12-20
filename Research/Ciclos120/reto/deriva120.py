"""Generar el desafío simétrico de deriva. No se puntúan lectores."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
from time import monotonic
from unittest.mock import patch

import numpy as np
import peliculas82 as src
from estres90 import atomic, read, digest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "build" / "ciclos120" / "deriva"
FOLDER = ROOT / "reto"
SEEDS = range(5600001, 5600049)
SETS = {"prueba": SEEDS[:24], "testigo": SEEDS[24:]}


def group(seed):
    assert seed in SEEDS
    return "prueba" if seed in SETS["prueba"] else "testigo"


def series(name, seed):
    assert name == "reto"
    arm = group(seed)
    with patch.object(src, "SETS", SETS):
        intact = list(src.series(arm, seed))[2:4]
        changes = src.design(arm, seed)[-3:]
    for j in range(4):
        r, h, stage, amp = intact[j % 2]
        cfg = dict(
            r, key=sha256(f"capilar/deriva120/v1/{seed}/{j}".encode()).hexdigest()[:24]
        )
        if j >= 2:
            cfg["artifact82"] = changes
            assert cfg["mode"] != "brillo"
        yield cfg, h, stage, amp


def publish(file, rows):
    seed = int(file.stem)
    arm = group(seed)
    with patch.object(src, "SETS", SETS):
        camera, A, E, (_, T), onset, width, power = src.design(arm, seed)
    assert [r["T"] for r in rows] == [T, None, T, None]
    assert rows[1]["fork"] == rows[3]["fork"] and rows[1]["fork"]
    paths = [FOLDER / "clips" / (r["key"] + ".mp4") for r in rows]
    for j, r in enumerate(rows):
        assert digest(paths[j]) == r["sha"]
        base = rows[j % 2]
        for field in (
            "seed",
            "T",
            "mode",
            "case",
            "start",
            "law",
            "pressure",
            "glove",
            "xy",
            "ceiling",
            "soft",
            "duration",
            "release",
            "pulse",
            "auto",
            "condition",
            "atten",
            "crf",
            "fork",
        ):
            assert r[field] == base[field]
        n = round(r["start"] * 30)
        protected = n + int(onset * 30) + 1
        delta = src.check_prefix(paths[j % 2], paths[j], protected) if j >= 2 else None
        fork = src.check_prefix(paths[j - 1], paths[j], r["fork"]) if j % 2 else None
        r.update(
            index82=j,
            camera81=camera,
            tissue81=A,
            exposure81=E,
            paired82=rows[j ^ 1]["key"],
            clean82=base["key"],
            source120=arm,
            artifactStart82=onset if j >= 2 else None,
            artifactDuration82=width if j >= 2 else None,
            artifactStrength82=power if j >= 2 else None,
            protectedFrames82=protected if j >= 2 else None,
            firstDifference82=delta,
            firstPerfusionDifference120=fork,
        )
    atomic(file, rows)


def init():
    import capturar82

    src.sim.pool_init()
    src.sim.ROOT = capturar82.HOME = ROOT
    src.sim.series = series
    src.sim.paint = src.render
    src.sim.save = publish


def generate(seed):
    import capturar82

    file = FOLDER / f"{seed}.json"
    if not file.exists():
        assert src.sim.work(("reto", seed)) == seed
    rows = read(file)
    assert len(rows) == 4
    for j, r in enumerate(rows):
        assert (r["seed"], r["index82"]) == (seed, j)
        capturar82.process((FOLDER / "clips" / (r["key"] + ".mp4"), r["sha"]))
    return seed


def main():
    if not __debug__:
        raise RuntimeError("No ejecutar con -O")
    (FOLDER / "clips").mkdir(parents=True, exist_ok=True)
    (ROOT / "raw").mkdir(exist_ok=True)
    t = monotonic()
    with ProcessPoolExecutor(3, initializer=init) as pool:
        tasks = [pool.submit(generate, s) for s in SEEDS]
        for i, job in enumerate(as_completed(tasks), 1):
            print("deriva", i, job.result(), round(monotonic() - t, 1), flush=True)


if __name__ == "__main__":
    main()

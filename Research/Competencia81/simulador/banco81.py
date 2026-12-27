"""Intervenciones de tejido y cámara separadas, con cinética congelada."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from time import monotonic
from unittest.mock import patch

import banco74 as banco
import numpy as np

ROOT = Path(__file__).resolve().parents[3] / "build/r81"
SETS = {
    "ajuste": range(3650001, 3650061),
    "prueba": range(3660001, 3660061),
    "testigo": range(3661001, 3661061),
}
SAVE = banco.sim.save
PAINT = banco.sim.paint


def factors(name, seed):
    index = seed - SETS[name].start
    cam = "examen" if index < 30 else "replica"
    if name == "testigo":
        return cam, 1.0, 1.0
    # Un diseño cruzado en cada cámara con diez manos por nivel tisular.
    order = np.random.default_rng([SETS[name].start, index // 30, 816]).permutation(30)
    j = int(order[index % 30])
    return cam, (2.0, 3.25, 4.5)[j % 3], (0.88, 1.16, 1.48, 1.8, 2.1)[(j // 3) % 5]


def series(name, seed):
    cam, tissue, exposure = factors(name, seed)
    for r, h, stage, amp in banco.series(cam, seed):
        yield dict(r, tissue81=tissue, exposure81=exposure), h, stage, amp


def render(h, r, dest, camera, fields):
    tissue = r["tissue81"]
    exposure = r["exposure81"]
    if tissue == exposure == 1.0:
        return PAINT(h, r, dest, camera, fields)
    ix, c, shine = h.layers[h.target]
    # Hand.local calcula los pesos ópticos de las 13 curvas a partir de c.
    # Fijarlos antes de modificar el contraste. Nunca escalar la curva en el tiempo.
    local = h.local(r)
    gain = h.gain
    try:
        h.layers[h.target] = (ix, c * np.float32(tissue), shine)
        h.gain = gain * np.float32(exposure)
        with patch.object(h, "local", lambda cfg: local):
            return PAINT(h, r, dest, camera, fields)
    finally:
        h.layers[h.target] = (ix, c, shine)
        h.gain = gain


def publish(file, rows):
    if file.stem.isdecimal():
        seed = int(file.stem)
        assert len(rows) == 6 and [r["T"] is not None for r in rows] == [
            True,
            False,
            True,
            False,
            False,
            False,
        ]
        cam, tissue, exposure = factors(file.parent.name, seed)
        for row in rows:
            assert row["seed"] == seed
            row.update(camera81=cam, tissue81=tissue, exposure81=exposure)
            clip = file.parent / "clips" / (row["key"] + ".mp4")
            assert sha256(clip.read_bytes()).hexdigest() == row["sha"]
    part = file.with_suffix(".part")
    SAVE(part, rows)
    part.replace(file)


def init():
    banco.sim.pool_init()
    banco.sim.ROOT = ROOT
    banco.sim.paint = render
    banco.sim.series = series
    banco.sim.save = publish


def main():
    if not __debug__:
        raise ValueError("No usar -O")
    for arm in SETS:
        assert not (ROOT / arm).exists() and not (ROOT / f"{arm}.json").exists()
    keys = set()
    hashes = set()
    for arm in SETS:
        (ROOT / arm / "clips").mkdir(parents=True)
    tic = monotonic()
    with ProcessPoolExecutor(7, initializer=init) as pool:
        jobs = {
            arm: [pool.submit(banco.sim.work, (arm, s)) for s in group]
            for arm, group in SETS.items()
        }
        for arm, tasks in jobs.items():
            rows = []
            for i, task in enumerate(tasks, 1):
                seed = task.result()
                batch = json.loads((ROOT / arm / f"{seed}.json").read_text())
                for r in batch:
                    assert r["key"] not in keys and r["sha"] not in hashes
                    keys.add(r["key"])
                    hashes.add(r["sha"])
                rows.extend(batch)
                if i % 5 == 0 or i == 1:
                    print(arm, i, round(monotonic() - tic, 1), flush=True)
            assert len(rows) == 360
            publish(ROOT / f"{arm}.json", rows)
            print(arm, len(rows), round(monotonic() - tic, 1), flush=True)


if __name__ == "__main__":
    main()

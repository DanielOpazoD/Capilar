"""Una recuperación y tres detenciones rígidas en el mismo pulpejo simulado."""

import hashlib
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import estres90 as core
import numpy as np

ROOT = Path(__file__).resolve().parents[3] / "build/ciclos204/frontera"
SEEDS = range(11200001, 11200065)
FOLDER = ROOT / "reto"
LIMIT = (0.0, 0.15, 0.115, 0.102)


def design(seed):
    assert seed in SEEDS
    i = seed - SEEDS.start
    cell = i % 16
    camera = ("examen", "replica")[cell // 8]
    amplified = (cell // 4) % 2
    dose = 3.25 if amplified else 1.0
    # Una mano por cuartil en cada celda y una celda por subintervalo del cuartil.
    q = int(np.random.default_rng([2041, cell]).permutation(4)[i // 16])
    sub = int(np.random.default_rng([2042, q]).permutation(16)[cell])
    t = float(
        1 + 7 * (q * 16 + sub + np.random.default_rng([2043, seed]).uniform()) / 64
    )
    return camera, dose, 1.0, t


def series(name, seed):
    r, h, stage, amp = next(core.series(name, seed))
    # El brazo óptico se aplica por mano, independientemente de la detención.
    arm = (seed - SEEDS.start) % 4
    for j, ceiling in enumerate(LIMIT):
        key = hashlib.sha256(f"capilar/frontera204/{seed}/{j}".encode()).hexdigest()[
            :24
        ]
        yield (
            dict(
                r,
                arm90=arm,
                key=key,
                case="parada" if j else "lento",
                mode="brusca" if j else "completa",
                ceiling=ceiling,
                soft=0.0,
                goal=None if j else r["virtual"],
            ),
            h,
            stage,
            amp,
        )


def publish(path, rows):
    seed = int(path.stem)
    cam, amp, exp, T = design(seed)
    assert len(rows) == 4
    states = list(series("reto", seed))
    t = np.arange(-round(rows[0]["start"] * 30), 301) / 30
    for j, (r, state) in enumerate(zip(rows, states, strict=True)):
        cfg, h, _, _ = state
        assert cfg["key"] == r["key"] and cfg["ceiling"] == r["ceiling"] == LIMIT[j]
        assert r["T"] == (None if j else T)
        assert core.digest(FOLDER / "clips" / (r["key"] + ".mp4")) == r["sha"]
        d = core.sim.fields(h, cfg, t)[3]
        if not j:
            prior = d
            assert abs(np.interp(T, t, d) - 0.1) < 0.002
            fork = None
        else:
            fork = int(np.flatnonzero(abs(prior - d) > 1e-11)[0])
            assert d.min() > 0.1 and abs(d[-1] - LIMIT[j]) < 1e-8
        r.update(
            slot=j,
            camera81=cam,
            tissue81=amp,
            exposure81=exp,
            arm90=core.ARMS[cfg["arm90"]],
            fork=fork,
            group=j,
            paired82=rows[0]["key"] if j else None,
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
    f = FOLDER / f"{seed}.json"
    if not f.exists() and core.sim.work(("reto", seed)) != seed:
        raise ValueError(seed)
    rows = core.read(f)
    assert len(rows) == 4
    for r in rows:
        assert r["seed"] == seed
        assert core.digest(FOLDER / "clips" / (r["key"] + ".mp4")) == r["sha"]
    return seed


def register(path):
    import preparar_extra

    preparar_extra.WORK = ROOT
    preparar_extra.process(path)
    return path.stem


def run():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    for folder in (FOLDER / "clips", ROOT / "registro"):
        folder.mkdir(exist_ok=True, parents=True)
    timer = time.monotonic()
    with ProcessPoolExecutor(4, initializer=init) as pool:
        tasks = [pool.submit(work, s) for s in SEEDS]
        try:
            for n, t in enumerate(as_completed(tasks), 1):
                print(
                    "escena",
                    n,
                    t.result(),
                    round(time.monotonic() - timer, 1),
                    flush=True,
                )
        except BaseException:
            for t in tasks:
                t.cancel()
            raise
        rows = [r for s in SEEDS for r in core.read(FOLDER / f"{s}.json")]
        assert len(rows) == len({r["key"] for r in rows}) == 256
        core.atomic(ROOT / "Manifiesto.json", rows)
        paths = [FOLDER / "clips" / (r["key"] + ".mp4") for r in rows]
        for n, key in enumerate(pool.map(register, paths), 1):
            if n % 8 == 0:
                print(
                    "registro", n, key, round(time.monotonic() - timer, 1), flush=True
                )


if __name__ == "__main__":
    run()

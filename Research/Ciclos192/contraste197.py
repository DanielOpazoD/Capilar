"""Intervención exploratoria posterior. Una toma y dos cambios de ganancia independientes."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
import numpy as np
from datos192 import W, ROOT, read, write
from sello196 import verify

SEEDS = range(10102001, 10102025)
ARMS = [("base", 1.0, 1.0), ("exposicion", 1.0, 1.48), ("tejido", 3.25, 1.0)]
OUT = W / "contraste"
FOLDER = OUT / "reto"


def design(seed):
    assert seed in SEEDS
    i = seed - SEEDS.start
    camera = ("examen", "replica")[i % 8 // 4]
    target = 6 + (i // 8 + np.random.default_rng([19732, seed]).uniform()) * 2 / 3
    return camera, 1.0, 1.0, float(target)


def series(group, seed):
    import estres90 as core

    pair = list(core.series(group, seed))[:2]
    for label, tissue, expo in ARMS:
        for j, (r, h, stage, amp) in enumerate(pair):
            key = sha256(f"capilar/post197/{seed}/{label}/{j}".encode()).hexdigest()[
                :24
            ]
            yield (
                dict(
                    r,
                    key=key,
                    arm90=(seed - SEEDS.start) % 4,
                    tissue81=tissue,
                    exposure81=expo,
                ),
                h,
                stage,
                amp,
            )


def save(path, rows):
    import estres90 as core

    assert len(rows) == 6
    for i, r in enumerate(rows):
        r.update(
            slot=i,
            group=ARMS[i // 2][0],
            camera=design(r["seed"])[0],
            arm=(r["seed"] - SEEDS.start) % 4,
        )
        assert r["T"] == (None if i % 2 else design(r["seed"])[3])
    core.atomic(path, rows)


def init():
    import estres90 as core, preparar_extra

    core.ROOT = OUT
    core.FOLDER = FOLDER
    core.SEEDS = SEEDS
    core.design = design
    core.init()
    core.sim.series = series
    core.sim.save = save
    preparar_extra.WORK = OUT


def one(seed):
    import estres90 as core, preparar_extra

    path = FOLDER / f"{seed}.json"
    if not path.exists():
        assert core.sim.work(("reto", seed)) == seed
    for r in read(path):
        clip = FOLDER / "clips" / (r["key"] + ".mp4")
        assert sha256(clip.read_bytes()).hexdigest() == r["sha"]
        preparar_extra.process(clip)
    return seed


def generate():
    verify()
    for p in (FOLDER / "clips", OUT / "registro"):
        p.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(8, initializer=init) as pool:
        for i, job in enumerate(as_completed([pool.submit(one, s) for s in SEEDS])):
            print(i + 1, job.result(), flush=True)
    allrows = sum([read(FOLDER / f"{s}.json") for s in SEEDS], [])
    assert len(set(r["sha"] for r in allrows)) == 144
    assert not set(SEEDS) & set(
        r["seed"]
        for p in ["Lecturas", "Transferencia", "Regresion"]
        for r in read(ROOT / (p + ".json"))
    )
    write(OUT / "Manifiesto.json", allrows)


if __name__ == "__main__":
    generate()

"""Ensayo pareado independiente. Escribir únicamente observaciones y referencias sintéticas."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
from time import monotonic

import capturar82
import generar168 as g
import numpy as np

BASE = g.base
HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2] / "build/ciclos180/contraste"
SEEDS = range(9100001, 9100049)
TISSUE = (1.0, 3.25)


def settings(seed):
    i = seed - SEEDS.start
    camera = ("examen", "replica")[i % 2]
    arm = (i // 2) % 4
    # Seis estratos de duración por combinación de cámara y perturbación.
    target = 6 + (i // 8 + np.random.default_rng([1831001, seed]).uniform()) / 3
    return camera, arm, target


def design(seed):
    camera, _, target = settings(seed)
    return camera, 1.0, 1.0, target


def series(group, seed):
    assert seed in SEEDS and group == "reto"
    _camera, arm, target = settings(seed)
    cases = list(BASE.series(group, seed))[2 * arm : 2 * arm + 2]
    assert cases[0][1] is cases[1][1]
    h = cases[0][1]
    cfg = []
    # Las configuraciones comparten la misma mano y el mismo calendario.
    for j in range(4):
        q, hand, _stage, _amp = cases[j % 2]
        assert hand is h
        r = dict(
            q,
            tissue81=TISSUE[j // 2],
            key=sha256(f"capilar/tissue/v1/{seed}/{j}".encode()).hexdigest()[:24],
        )
        assert r["virtual"] == target and r["arm90"] == arm and r["exposure81"] == 1.0
        assert r["goal"] == (None if j % 2 else target)
        cfg.append(r)
    for j in [0, 1]:
        pair = [
            {k: v for k, v in r.items() if k not in ("key", "tissue81")}
            for r in (cfg[j], cfg[j + 2])
        ]
        assert pair[0] == pair[1]
    for j, r in enumerate(cfg):
        yield r, h, *cases[j % 2][2:]


def save(path, rows):
    assert len(rows) == 4
    seed = int(path.stem)
    camera, arm, target = settings(seed)
    assert rows[1]["fork"] == rows[3]["fork"] and rows[1]["fork"] > 0
    for j, r in enumerate(rows):
        assert r["T"] == (None if j % 2 else target)
        r.update(
            slot=j,
            tissue81=TISSUE[j // 2],
            multiplicador=TISSUE[j // 2],
            camera81=camera,
            arm90=BASE.ARMS[arm],
            exposure81=1.0,
            paired82=rows[j ^ 1]["key"],
            contrastPair=rows[j ^ 2]["key"],
            target=target,
        )
    BASE.atomic(path, rows)


def init():
    g.ROOT = WORK
    g.FOLDER = WORK / "reto"
    g.SEEDS = SEEDS
    g.setup()
    BASE.design = design
    BASE.init()
    BASE.sim.save = save
    BASE.sim.series = series
    assert BASE.sim.ROOT == capturar82.HOME == WORK


def produce(seed):
    path = WORK / "reto" / f"{seed}.json"
    if not path.exists():
        assert BASE.sim.work(("reto", seed)) == seed
    rows = BASE.read(path)
    for r in rows:
        movie = path.parent / "clips" / (r["key"] + ".mp4")
        assert BASE.digest(movie) == r["sha"]
        out = WORK / "raw" / (r["key"] + ".npz")
        if not out.exists():
            row, x = capturar82.sense(movie)
            tmp = out.with_suffix(".tmp.npz")
            np.savez(
                tmp,
                digest=r["sha"],
                x=x if x is not None else np.empty(0),
                start=row["seg"]["start"] if x is not None else -1,
            )
            tmp.replace(out)
        with np.load(out, allow_pickle=False) as f:
            assert f["digest"].item() == r["sha"] and (
                f["x"].size == 0 or f["x"].shape[:2] == (39, 150)
            ), f["x"].shape
            r["profile"] = bool(f["x"].size)
    return rows


if __name__ == "__main__":
    assert __debug__
    for p in [WORK / "reto/clips", WORK / "raw"]:
        p.mkdir(exist_ok=True, parents=True)
    start = monotonic()
    done = {}
    with ProcessPoolExecutor(3, initializer=init) as pool:
        for future in as_completed([pool.submit(produce, s) for s in SEEDS]):
            records = future.result()
            done[records[0]["seed"]] = records
            print(len(done), round(monotonic() - start, 1), flush=True)
    manifest = [r for seed in SEEDS for r in done[seed]]
    assert len({v["key"] for v in manifest}) == len(manifest) == 192
    for dest in [WORK, HERE]:
        BASE.atomic(dest / "Manifiesto.json", manifest)

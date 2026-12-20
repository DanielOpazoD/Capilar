import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import numpy as np
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulador"))
import peliculas82 as b
from capturar82 import process

sim = b.sim
NAME = "replica82"
SEEDS = range(3710001, 3710097)


def design(s):
    i = s - SEEDS.start
    rng = np.random.default_rng([s, 824])
    cam = "examen" if i < 48 else "replica"
    a, e = 1.0, 1.0
    if (i // 24) % 2:
        a = float(rng.choice([2.0, 3.25, 4.5]))
        e = float(rng.choice([0.88, 1.16, 1.48, 1.8, 2.10]))
    t = float(rng.uniform(6, 8) if i % 2 == 0 else rng.uniform(8, 9.5))
    pulse = (
        min(9.1, t + float(rng.uniform(-0.2, 0.1))),
        float(rng.uniform(0.55, 1.7)),
        float(rng.uniform(0.11, 0.31)),
    )
    return cam, a, e, t, pulse


def series(name, s):
    cam, a, e, t, pulse = design(s)
    src = list(b.gen.banco.series(cam, s))
    for j, k in enumerate([2, 3, 2, 3, 3, 5]):
        r, h, stage, amp = src[k]
        r = dict(r, tissue81=a, exposure81=e)
        if k == 2:
            r.update(
                mode="completa", ceiling=0.0, flare=0.0, duration=1.0, goal=t, virtual=t
            )
            if j == 2:
                r = b.alternate(r, s, k)
        if k == 3:
            r.update(virtual=t, goal=None)
        if j in (3, 4):
            r.update(mode="optico" if j == 3 else "brillo", artifact82=pulse)
        r["key"] = sha256(f"82b/{s}/{j}".encode()).hexdigest()[:24]
        yield r, h, stage, amp


def init():
    sim.pool_init()
    sim.ROOT = b.ROOT
    sim.series = series
    sim.paint = b.render


def run(s):
    folder = b.ROOT / NAME
    sim.work((NAME, s))
    dest = folder / f"{s}.json"
    cam, a, e, t, pulse = design(s)
    rows = json.loads(dest.read_text())
    assert [r["T"] for r in rows] == [t, None, t, None, None, None]
    clips = []
    for j, r in enumerate(rows):
        r.update(camera81=cam, index82=j, tissue81=a, exposure81=e)
        path = folder / "clips" / (r["key"] + ".mp4")
        assert sha256(path.read_bytes()).hexdigest() == r["sha"]
        clips.append(path)
        if j in [2, 3, 4]:
            n = round(30 * r["start"]) + int(30 * (t if j == 2 else pulse[0])) + 1
            r["firstDifference"] = b.check_prefix(clips[0 if j == 2 else 1], path, n)
    dest.write_text(json.dumps(rows))
    for r, f in zip(rows, clips):
        process((f, r["sha"]))
    return s


if __name__ == "__main__":
    (b.ROOT / NAME / "clips").mkdir(parents=True)
    with ProcessPoolExecutor(9, initializer=init) as pool:
        for s in pool.map(run, SEEDS):
            print(s, flush=True)

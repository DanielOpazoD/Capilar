"""Confirmación por parejas sin modificar el motor."""
import json
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

from banco_video80 import alternate, same_prefix, digest
from simulador import banco81 as gen

sim = gen.banco.sim
ROOT = gen.ROOT / "pareado"
HERE = Path(__file__).parent
ARMS = {"prueba": 3670001, "testigo": 3671001}


def series(arm, seed):
    ix = seed - ARMS[arm]
    cam, tissue, exposure = gen.factors(arm, gen.SETS[arm].start + ix % 10 + 30 * (ix // 10))
    extras = []
    for j, (r, h, stage, amp) in enumerate(gen.banco.series(cam, seed)):
        r = dict(r, tissue81=tissue, exposure81=exposure)
        if j in (0, 2):
            r.update(mode="completa", ceiling=0., flare=0., duration=1.)
            extras.append((alternate(r, seed, j), h, stage, amp))
        yield r, h, stage, amp
    yield from extras


@lru_cache
def reader():
    from lector81 import Lector81
    return Lector81()


def process(pair):
    arm, seed = pair
    sim.ROOT, sim.paint, sim.series = ROOT, gen.render, series
    folder = ROOT / arm
    dest = folder / f"{seed}.json"
    if not dest.exists():
        sim.work(pair)
    rows = json.loads(dest.read_text())
    clips = [folder / "clips" / (r["key"] + ".mp4") for r in rows]
    assert len(rows) == 8
    for j, k in [(0, 6), (2, 7)]:
        r = rows[j]
        assert r["T"] == rows[k]["T"] and r["mode"] == "completa" and rows[k]["mode"] == "rebote"
        same_prefix(clips[j], clips[k], round(r["start"] * 30) + int(30 * r["T"]) + 1)
    for r, clip in zip(rows, clips):
        assert digest(clip) == r["sha"]
        result = reader().analizar(clip)
        r.update(base=result["base"], event=result["event"], arm=arm)
    return rows


if __name__ == "__main__":
    jobs = [(arm, start + i) for arm, start in ARMS.items() for i in range(20)]
    for arm in ARMS:
        (ROOT / arm / "clips").mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(8, initializer=sim.pool_init) as pool:
        for i, records in enumerate(pool.map(process, jobs), 1):
            (ROOT / f"read{i}.json").write_text(json.dumps(records))
            print(i, flush=True)

"""Bancos de desarrollo adicionales de 81. Nunca forman parte del examen."""

import json
from concurrent.futures import ProcessPoolExecutor
from time import monotonic

import banco81 as sim

GROUPS = {"escuelaA": range(3651001, 3651061), "escuelaB": range(3652001, 3652061)}


def init():
    sim.SETS.update(GROUPS)
    sim.init()


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("No usar -O")
    for name in GROUPS:
        assert (
            not (sim.ROOT / name).exists() and not (sim.ROOT / f"{name}.json").exists()
        )
    for name in GROUPS:
        (sim.ROOT / name / "clips").mkdir(parents=True, exist_ok=False)
    tic = monotonic()
    hashes = set()
    keys = set()
    with ProcessPoolExecutor(4, initializer=init) as pool:
        pending = {
            name: [pool.submit(sim.banco.sim.work, (name, s)) for s in seeds]
            for name, seeds in GROUPS.items()
        }
        for name, items in pending.items():
            rows = []
            for i, item in enumerate(items, 1):
                seed = item.result()
                batch = json.loads((sim.ROOT / name / f"{seed}.json").read_text())
                for r in batch:
                    assert r["key"] not in keys and r["sha"] not in hashes
                    hashes.add(r["sha"])
                    keys.add(r["key"])
                rows.extend(batch)
                if i == 1 or i % 5 == 0:
                    print(name, i, round(monotonic() - tic, 1), flush=True)
            assert len(rows) == 360
            sim.publish(sim.ROOT / f"{name}.json", rows)
            print(name, len(rows), round(monotonic() - tic, 1), flush=True)

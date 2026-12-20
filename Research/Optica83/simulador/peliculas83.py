"""Réplica de examen con el generador y las verificaciones de 82."""

from concurrent.futures import ProcessPoolExecutor
from time import monotonic

import peliculas82 as base

ROOT = base.ROOT.parent / "r83"
SETS = {"prueba": range(3720001, 3720049), "testigo": range(3721001, 3721049)}


def configure():
    base.ROOT = ROOT
    base.SETS = SETS


def init():
    configure()
    base.init()


def main():
    if not __debug__:
        raise ValueError("No usar -O")
    configure()
    keys, hashes = set(), set()
    for group in SETS:
        assert not (ROOT / group).exists() and not (ROOT / f"{group}.json").exists()
    for group in SETS:
        (ROOT / group / "clips").mkdir(parents=True)
    start = monotonic()
    with ProcessPoolExecutor(7, initializer=init) as pool:
        jobs = {
            g: [pool.submit(base.sim.work, (g, s)) for s in seeds]
            for g, seeds in SETS.items()
        }
        for group, tasks in jobs.items():
            rows = []
            for i, task in enumerate(tasks, 1):
                seed = task.result()
                assert seed == SETS[group][i - 1]
                batch = base.json.loads((ROOT / group / f"{seed}.json").read_text())
                assert len(batch) == 10
                for rec in batch:
                    assert rec["key"] not in keys and rec["sha"] not in hashes
                    keys.add(rec["key"])
                    hashes.add(rec["sha"])
                rows.extend(batch)
                if i == 1 or i % 4 == 0:
                    print(group, i, round(monotonic() - start, 1), flush=True)
            base.publish(ROOT / f"{group}.json", rows)


if __name__ == "__main__":
    main()

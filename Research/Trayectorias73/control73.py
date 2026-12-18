"""Prueba de ordenación previa y controles de calibración posteriores al cierre de 71."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import banco73 as b

BASE = b.ROOT / "control"
BASE.mkdir(exist_ok=True)
b.sim.ROOT = BASE
b.sim.SETS = {
    k: range(3120001 + 1000 * i, 3120081 + 1000 * i) for i, k in enumerate(b.TEST)
}


def main():
    phase = sys.argv.pop(1)
    if phase in ("pintar", "observar"):
        sys.argv[1:] = list(b.TEST)
        if phase == "pintar":
            b.sim.main()
        else:
            import extraer72

            extraer72.main()
    elif phase == "lectores":
        import lotes72 as l
        from capas66 import save

        l.torch.set_num_threads(2)
        nets = l.inferir72.load()
        for name in b.TEST:
            # Preselección sin eventos de 67, igual en los dos métodos.
            save(
                BASE / (name + "-previo.json"),
                [
                    dict(key=r["key"], event=None)
                    for r in l.read(BASE / (name + ".json"))
                ],
            )
            if not l.raw(name).exists():
                l.prepare(name)
            if not l.archive(name).exists():
                l.run(name, nets)
    elif phase == "luces":
        from perturbar72 import pool_init, tasks, work

        (BASE / "reto").mkdir(exist_ok=True)
        jobs = list(tasks("reto"))
        assert len(jobs) == 512
        with ProcessPoolExecutor(
            int(os.getenv("WORKERS", "4")), initializer=pool_init
        ) as pool:
            for i, _ in enumerate(pool.map(work, jobs)):
                if i % 64 == 63:
                    print(i + 1, flush=True)
        import lotes72 as l
        import numpy as np

        paths = sorted((BASE / "reto").glob("*.json"))
        assert len(paths) == 512
        items = [
            (r["key"], np.load(p.with_suffix(".npy"), allow_pickle=False))
            for p in paths
            if (r := l.read(p))["trial"]
        ]
        np.savez(l.raw("reto"), keys=[k for k, _ in items], x=[x for _, x in items])
        l.torch.set_num_threads(2)
        l.run("reto", l.inferir72.load())
    else:
        raise ValueError(phase)


if __name__ == "__main__":
    main()

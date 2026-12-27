"""Procesar una cohorte con la cadena de referencia y las cuatro intervenciones ópticas."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import banco74 as b

b.setup()
BLOCK = os.environ["BANCO74"]
BASE = b.ROOT
NTRIALS = (len(b.SETS["examen"]) // 5) * 32


def main():
    phase = sys.argv.pop(1)
    if phase in ("pintar", "observar"):
        sys.argv[1:] = list(b.TEST)
        if phase == "pintar":
            b.sim.main()
        else:
            import extraer72

            extraer72.main()
    elif phase == "base":
        import time

        import referencia72 as ref

        ref.init()
        ref.torch.set_num_threads(2)
        nets = [ref.ref.load(i) for i in range(3)]
        with ProcessPoolExecutor(
            int(os.getenv("NCPU", "8")), initializer=ref.init
        ) as pool:
            for name in b.TEST:
                while not (BASE / name / "clips").exists():
                    time.sleep(3)
                if not (BASE / (name + "-previo.json")).exists():
                    ref.ref.prior(name, pool, nets)
                    print(name, "referencia", flush=True)
    elif phase == "tablas":
        import preparar73 as prep

        prep.ROOT = b.HOME
        (prep.ROOT / "tablas").mkdir(exist_ok=True)
        prep.BANKS[BLOCK] = (BASE, prep.NAMES)
        prep.torch.set_num_threads(2)
        prep.verify()
        cfg = prep.checked()
        models = prep.load()
        for name in prep.NAMES:
            if not prep.meta(BLOCK, name).exists():
                prep.prepare(BLOCK, name, models, cfg)
    elif phase == "lectores":
        import lotes72 as l

        l.torch.set_num_threads(2)
        nets = l.inferir72.load()
        for name in b.TEST:
            if not l.raw(name).exists():
                l.prepare(name)
            if not l.archive(name).exists():
                l.run(name, nets)
    elif phase == "luces":
        from perturbar72 import pool_init, tasks

        from luces74 import work

        (BASE / "reto").mkdir(exist_ok=True)
        jobs = list(tasks("reto"))
        assert len(jobs) == NTRIALS
        with ProcessPoolExecutor(
            int(os.getenv("WORKERS", "4")), initializer=pool_init
        ) as pool:
            for i, _ in enumerate(pool.map(work, jobs)):
                if i % 64 == 63:
                    print(i + 1, flush=True)
        import lotes72 as l
        import numpy as np

        paths = sorted((BASE / "reto").glob("*.json"))
        assert len(paths) == NTRIALS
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

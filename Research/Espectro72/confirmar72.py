"""Cohorte de confirmación independiente de 72B. Ejecutar como programa separado."""

import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import banco72


def isolate():
    base = banco72.HERE.parents[1] / "build/r72/confirmacion"
    base.mkdir(exist_ok=True)
    banco72.ROOT = base
    banco72.SETS = {
        k: range(3_000_001 + i * 1000, 3_000_161 + i * 1000) for i, k in enumerate(banco72.TEST)
    }
    return base


BASE = isolate()


def main():
    mode = sys.argv.pop(1)
    if mode == "pintar":
        sys.argv[1:] = list(banco72.TEST)
        banco72.main()
    elif mode == "observar":
        import extraer72

        sys.argv[1:] = list(banco72.TEST)
        extraer72.main()
    elif mode == "previo":
        import referencia72 as ref

        ref.init()
        ref.torch.set_num_threads(2)
        nets = [ref.ref.load(i) for i in range(3)]
        with ProcessPoolExecutor(int(os.getenv("NCPU", "9")), initializer=ref.init) as pool:
            for name in banco72.TEST:
                while not (BASE / name / "clips").exists():
                    time.sleep(3)
                if not (BASE / (name + "-previo.json")).exists():
                    ref.ref.prior(name, pool, nets)
                    print(name, "referencia", flush=True)
    elif mode == "luces":
        from perturbar72 import pool_init, tasks, work

        (BASE / "reto").mkdir(exist_ok=True)
        while not (BASE / "replica.json").exists():
            time.sleep(3)
        jobs = list(tasks("reto"))
        assert len(jobs) == 1024
        with ProcessPoolExecutor(int(os.getenv("NCPU", "5")), initializer=pool_init) as pool:
            for i, _ in enumerate(pool.map(work, jobs)):
                if i % 64 == 63:
                    print(i + 1, flush=True)
    elif mode == "datos":
        import lotes72 as l

        l.torch.set_num_threads(3)
        for name in (*banco72.TEST, "reto"):
            if name == "reto":
                while len(list((BASE / name).glob("*.json"))) < 1024:
                    time.sleep(3)
            else:
                while not (BASE / "puntos" / name / "index.json").exists():
                    time.sleep(3)
            if not l.raw(name).exists():
                l.prepare(name)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main()

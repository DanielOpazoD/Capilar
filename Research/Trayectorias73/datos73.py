"""Extraer datos separados por propósito. Los controles de luz se aplican a píxeles."""

import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import banco73 as bank
from banco73 import ROOT, SETS, TEST, TRAIN

bank.setup()


def wait(p):
    for _ in range(3600):
        if p.is_file():
            return
        time.sleep(2)
    raise TimeoutError(p)


def main():
    mode = sys.argv.pop(1)
    if mode == "puntos":
        import extraer72

        for name in (*TRAIN, *TEST):
            wait(ROOT / (name + ".json"))
            sys.argv[1:] = [name]
            extraer72.main()
    elif mode == "etiquetas":
        import numpy as np
        import paquete71 as p
        from capas66 import save, sha

        p.series = bank.series
        p.fields = bank.sim.fields
        p.ROOT = ROOT
        p.SETS = SETS
        archive = ROOT.parent / "r72/banco72.npz"
        assert (
            sha(archive)
            == "b3833bc6648a5d934051aa87383cee8602f3ee7c34adba4d08b7b40322ef49b1"
        )
        packed = {}
        groups = {}
        for name, total in zip(TRAIN, (5184, 864), strict=True):
            wait(ROOT / "puntos" / name / "index.json")
            new = p.labels(name)
            assert np.array_equal(
                new["label"][:, 1].reshape(-1, 6),
                np.tile([1, 0, 1, 0, 1, 1], (len(SETS[name]), 1)),
            )
            with np.load(archive, allow_pickle=False) as f:
                for key, shape in p.SHAPE.items():
                    k = name + "_" + key
                    x = np.concatenate([f[k], new[key]])
                    assert x.shape == (total, *shape) and np.isfinite(x).all()
                    packed[k] = x
            groups[name] = dict(
                hands=total // 6,
                films=total,
                visible=int(packed[name + "_label"][:, 0].sum()),
                newTriples=2 * len(SETS[name]),
            )
        path = ROOT / "banco73.npz"
        np.savez_compressed(path, **packed)
        save(
            ROOT / "entrada.json",
            dict(sha256=sha(path), bytes=path.stat().st_size, parts=groups),
        )
        print(groups)
    elif mode == "base":
        import referencia72 as ref

        ref.init()
        ref.torch.set_num_threads(2)
        nets = [ref.ref.load(i) for i in range(3)]
        with ProcessPoolExecutor(
            int(os.getenv("NCPU", "7")), initializer=ref.init
        ) as pool:
            for name in TEST:
                wait(ROOT / (name + ".json"))
                if not (ROOT / (name + "-previo.json")).exists():
                    ref.ref.prior(name, pool, nets)
                print(name, "67", flush=True)
    elif mode == "luces":
        from perturbar72 import pool_init, tasks, work

        (ROOT / "reto").mkdir(exist_ok=True)
        wait(ROOT / "replica.json")
        jobs = list(tasks("reto"))
        assert len(jobs) == 1024
        with ProcessPoolExecutor(
            int(os.getenv("NCPU", "7")), initializer=pool_init
        ) as pool:
            for i, _ in enumerate(pool.map(work, jobs)):
                if i % 64 == 63:
                    print(i + 1, flush=True)
    elif mode == "lectores":
        import lotes72 as l

        l.torch.set_num_threads(3)
        models = l.inferir72.load()
        for name in (*TEST, "reto"):
            if name == "reto":
                while len(list((ROOT / name).glob("*.json"))) < 1024:
                    time.sleep(3)
            else:
                wait(ROOT / "puntos" / name / "index.json")
            if not l.raw(name).exists():
                l.prepare(name)
            if not l.archive(name).exists():
                l.run(name, models)
    else:
        raise ValueError(mode)


if __name__ == "__mp_main__":
    import paquete71 as p

    p.series = bank.series
    p.fields = bank.sim.fields
    p.ROOT = ROOT
    p.SETS = SETS
if __name__ == "__main__":
    main()

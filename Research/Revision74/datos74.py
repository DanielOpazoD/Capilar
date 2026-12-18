"""Extraer datos separados por propósito. Los controles de luz se aplican a píxeles."""

import sys
import time

import banco74 as bank
from banco74 import TRAIN

bank.setup()
ROOT, SETS = bank.ROOT, bank.SETS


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

        for name in TRAIN:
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
        archive = ROOT.parent / "r73/banco73.npz"
        assert (
            sha(archive)
            == "ef24f4ea5b1f7d58fab37bfe5c0265aeb88e2523c9c0fa946e1045e119097325"
        )
        packed = {}
        groups = {}
        for name, total in zip(TRAIN, (7104, 1248), strict=True):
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
        path = ROOT / "banco74.npz"
        np.savez_compressed(path, **packed)
        save(
            ROOT / "entrada.json",
            dict(sha256=sha(path), bytes=path.stat().st_size, parts=groups),
        )
        print(groups)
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

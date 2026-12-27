"""Verdad latente por zona y curva, independiente de los comparadores."""

from time import monotonic, sleep
from unittest.mock import patch

import luz168 as luz
import numpy as np
import reconstruir168 as rec

from generar import W, d, g, s

ARMS = {"173": s.SETS["173"], "deriva": {"reto": d.SEEDS}, "estres": {"reto": g.SEEDS}}


def plan(k):
    return W / k, ARMS[k]


original = luz.scene


def scene(k, arm, seed):
    if k == "deriva":
        return list(d.series(arm, seed)), luz.read(d.FOLDER / f"{seed}.json")
    return original(k, arm, seed)


def create(k):
    with (
        patch.object(luz, "plan", plan),
        patch.object(luz, "scene", scene),
        patch.object(rec, "plan", plan),
        patch.object(rec, "scene", scene),
    ):
        out = W / "luz"
        out.mkdir(exist_ok=True)
        canonical = rec.reconstruct(k)
        parts = [
            luz.one((k, arm, seed)) for arm, seeds in ARMS[k].items() for seed in seeds
        ]
        path = W / k / "referencia.npz"
        if not path.exists():
            tmp = path.with_suffix(".tmp.npz")
            np.savez(
                tmp,
                keys=np.concatenate([p["keys"] for p in parts]),
                d=np.concatenate([p["d"] for p in parts]),
            )
            tmp.replace(path)
        with patch.object(luz, "OUT", out):
            assert luz.merge(k, parts) == len(canonical["keys"])
        with np.load(out / f"{k}.npz", allow_pickle=False) as labels:
            for key, value in canonical.items():
                np.testing.assert_array_equal(labels[key], value)
        print("Referencia reconstruida", k, flush=True)


if __name__ == "__main__":
    assert __debug__
    luz.src.sim.pool_init()
    todo = set(ARMS)
    deadline = monotonic() + 2400
    while todo:
        assert monotonic() < deadline
        for k in sorted(todo):
            if (W / k / "ready.json").is_file():
                create(k)
                todo.remove(k)
        if todo:
            sleep(5)

"""Otra cohorte con exposición y familias diferentes. Sin entrenar de nuevo."""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch

import examen674
from banco671 import WORK
from reserva674 import assemble

REPLICA = WORK / "replica674"


def compute(job):
    from base671 import read_batch

    torch.set_num_threads(1)
    key, start = job
    batch = [assemble(key, start, b) for b in (False, True)]
    z, q, pos, t, g, c, f = [np.concatenate(x) for x in zip(*batch, strict=True)]
    old = read_batch(z, q, pos)
    np.savez(REPLICA / f"{start}.npz", z=z, q=q, pos=pos, t=t, g=g, c=c, f=f, old=old)
    return start


def run():
    REPLICA.mkdir(exist_ok=True)
    tasks = [
        (name, seed)
        for name, first, n in [
            ("mixto", 17500000, 1024),
            ("factorial", 17600000, 256),
            ("borde", 17700000, 256),
        ]
        for seed in range(first, first + n, 32)
    ]
    with ProcessPoolExecutor(9) as pool:
        for s in pool.map(
            compute,
            [task for task in tasks if not (REPLICA / f"{task[1]}.npz").exists()],
        ):
            print(s, flush=True)
    torch.set_num_threads(1)
    runtime = examen674.setup()
    chunks = []
    for _, seed in tasks:
        with np.load(REPLICA / f"{seed}.npz") as d:
            old = d["old"]
            result = examen674.predict(runtime, d["z"], d["q"], d["pos"], old)
            chunks.append((d["f"], d["g"], d["c"], d["t"], old, result))
    keys = ("f", "g", "c", "t", "old", "new")
    values = tuple(np.concatenate(v) for v in zip(*chunks, strict=True))
    np.savez(REPLICA / "valores.npz", **dict(zip(keys, values, strict=True)))
    with np.load(WORK / "examen674.npz") as prev:
        if np.intersect1d(prev["f"], values[0]).size:
            raise ValueError("Familias repetidas")
        total = tuple(
            np.concatenate((prev[k], v)) for k, v in zip(keys, values, strict=True)
        )
    if len(values[0]) != 27648 or len(np.unique(values[0])) != 1536:
        raise ValueError("Réplica incompleta")
    for name, data in [("Replica", values), ("Conjunto", total)]:
        result = examen674.summarize(data, f"{name}674.csv")
        (WORK / f"{name}674.json").write_text(json.dumps(result, indent=2) + "\n")
        print(name, result)


if __name__ == "__main__":
    run()

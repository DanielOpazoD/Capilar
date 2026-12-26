"""Familias sintéticas para entrenamiento. La red desconoce motor, índice y semilla."""

import numpy as np
from objetivo608 import family


def simulate(seed):
    rng = np.random.default_rng([609, seed])
    g = rng.choice(["590", "596", "602", "594"], p=[0.32, 0.37, 0.26, 0.05])
    fam, color = family(g, seed, shift=rng.random() < 0.43)
    z, q, pos = [np.stack([r[j] for r in fam]).astype("f") for j in (3, 4, 5)]
    path = np.stack([r[2] for r in fam]).astype("f")
    label = np.array(
        [
            [
                k == "llega",
                k in ("llega", "detenida", "mixta", "pendiente"),
                k == "mixta",
                d,
            ]
            for k, d, *_ in fam
        ],
        "f",
    )
    assert np.array_equal(label[:, 0], np.arange(8) == 0)
    assert np.allclose(label[:, 1], [1, 1, 0, 0, 0, 0, 1, 1])
    return z, q, pos, color, path, label


def make(start, families, processes=3):
    from multiprocessing import get_context
    import contextlib

    ctx = (
        get_context("spawn").Pool(processes)
        if processes
        else contextlib.nullcontext(None)
    )
    with ctx as pool:
        stream = (
            pool.imap(simulate, range(start, start + families), chunksize=8)
            if pool
            else map(simulate, range(start, start + families))
        )
        for i, batch in enumerate(stream):
            if not i:
                buf = [np.empty((families,) + x.shape, "f") for x in batch]
            for a, x in zip(buf, batch):
                a[i] = x
    return buf

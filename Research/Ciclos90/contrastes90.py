"""Comparación emparejada. El lector nunca recibe la identidad de la pareja."""

import numpy as np
from evidencia90 import CACHE, OLD, ROOT, read, write, samples
from motor90 import dataset, run
import torch


def stats(rr, events):
    key = {(r["seed"], r["slot"]): i for i, r in enumerate(rr)}
    pairs = [
        (i, key.get((s, j)))
        for (s, k), i in key.items()
        for j in ([8, 9] if k == 3 else [])
    ]
    return [p for p in pairs if None not in p]


def controls():
    torch.set_num_threads(3)
    rows, a = dataset(89)
    records = [r for r in rows if r["idx"] is not None]
    pairs = stats(records, a.anchor)
    results = {}
    for slot in [8, 9]:
        ij = [p for p in pairs if records[p[1]]["slot"] == slot]
        i, j = np.array(ij).T
        # Both rows have the same latent recovery and no crossing.
        x = a.x
        dif = np.abs(x[i] - x[j])
        moving = dif[:, :, 81:83].max((1, 2))
        results[slot] = dict(
            pairs=len(i),
            apparent=int(sum(bool(a.anchor[q]) and not a.anchor[p] for p, q in ij)),
            peakDifference={
                str(k): float(np.median(dif[:, :, k].max(1))) for k in [79, 86, 95]
            },
            maxSlope=float(np.median(moving)),
        )
    print(results)
    write(ROOT / "Contrastes89.json", results)


if __name__ == "__main__":
    controls()

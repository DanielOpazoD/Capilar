"""Expone indicadores del lector congelado junto a su propia decisión, sin conocer la referencia."""

import json
import sys
import numpy as np
from contacto546 import GROUPS, Z, folder
from lector538 import single
from lector544 import cuts
from decision544 import inspect, choose
from sellar544 import verify
from inferir543 import predict


def indicators(a, r, p, thresholds):
    ids = np.flatnonzero(a[:, 140] > 0)
    if len(ids) < 19 or a[ids[-1], 140] > 3.7 or np.any(a[: ids[-1] + 1, 140] <= 0):
        return [np.nan, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    h = ids[-1] + 1
    v = single(a[:h], r, p[:, :, :4])
    row = np.r_[
        v,
        p[2:, h - 10 : h, 4].mean(),
        r["confidence"],
        r["second"],
        r["veto"],
        (a[7:h, 99:124].min(0) > 0.35).mean(),
        a[:h, 145].mean(),
        a[0, 143],
    ]
    stable, score, t, _, _ = inspect(row)
    time = choose(row, thresholds)[0]
    e, hit, _, level = v[67:83].reshape(4, 4).mean(0)
    return [time, stable, score, t, e, hit, level, v[7], v[8], row[118], row[123], v[6]]


def run(group):
    verify()
    thresholds = cuts()
    ms = []
    blocks = []
    for s in GROUPS[group]:
        with np.load(folder(s) / f"data/{s}.npz") as f:
            ms.extend(json.loads(str(f["meta"])))
            blocks.append(f["x"])
    x = np.concatenate(blocks)
    r = []
    for i in range(0, len(x), 144):
        part = x[i : i + 144]
        p = predict(part)
        r.extend(indicators(a, b, z, thresholds) for a, b, z in zip(part, ms[i:], p))
        if i % 576 == 0:
            print(group, i, flush=True)
    r = np.array(r)
    np.save(Z / (group + "544.npy"), r)
    return r[:, 0]


if __name__ == "__main__":
    for k in sys.argv[1:]:
        run(k)

"""Localizar los cambios de admisión sin modificar ninguna lectura publicada."""

import numpy as np
import torch
from evidencia90 import ROOT, CACHE, read, write
from previo80 import sense
from datos83 import prepare
from datos82 import from_video


def inspect():
    torch.set_num_threads(1)
    selected = [q["key"] for q in read(ROOT / "r95/Relectura.json") if q["changes"]]
    where = CACHE / "95"
    stats = []
    for r in read(ROOT / "r95/Lecturas.json"):
        if r["key"] not in selected:
            continue
        key = r["key"]
        row, full = sense(where / r["arm"] / "clips" / f"{key}.mp4")
        with np.load(where / f"raw/{key}.npz") as f:
            x = f["x"]
        with np.load(where / "perfiles.npz") as f:
            v = f["v"][r["idx"]]
        a = dict(
            key=key,
            rawEqual=bool(np.array_equal(full, x)),
            priorEqual=row["event"] == r["prior"],
            reference82=r["origin"],
            batchSizes={},
        )
        for n in (1, 2, 16, 64, 128):
            rr = [dict(idx=i, prior=r["prior"], onset=r["onset"]) for i in range(n)]
            rr, z, votes = prepare(rr, *from_video(rr, np.repeat(x[None], n, axis=0)))
            a["batchSizes"][n] = dict(
                origin=rr[0]["base"],
                maxDelta=float(abs(votes[0] - v).max()),
                component=int(abs(votes[0] - v).argmax()),
            )
        stats.append(a)
    print(stats)
    write(ROOT / "r95/Concordancia.json", stats)


if __name__ == "__main__":
    inspect()

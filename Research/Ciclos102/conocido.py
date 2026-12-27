"""Releer las diez tomas históricas de la mano 4305038. Solo desarrollo."""

import sys
import numpy as np
import torch
from motor102 import dataset, run, fixed, inference
from campo102 import ROOT, read, write
from evidencia102 import AXIS, sigmoid


def challenge(k):
    root = ROOT / f"r{k}"
    read(root / "Sello.json")
    rows, a = dataset(101)
    rec = [r for r in rows if r["idx"] is not None]
    keep = np.array([r["seed"] == 4305038 for r in rec])
    a = a.subset(keep)
    sub = [r for r in rec if r["seed"] == 4305038]
    assert len(sub) == 10
    nets, p, module = fixed(k)
    events, why = run(k, a)
    vote, dep, _, date, *_ = inference(module, nets, a)
    c = sigmoid(vote).mean(1)
    assert np.allclose(c[3, :35], c[9, :35], atol=1e-5)
    results = []
    for i, r in enumerate(sub):
        item = dict(
            key=r["key"],
            slot=r["slot"],
            truth=r["T"],
            answer=events[i],
            reason=why[i],
            p=c[i].tolist(),
            deficit=dep[i].mean(0).tolist(),
            date=np.median(date[i], axis=0).tolist(),
        )
        results.append(item)
        if i in [2, 3, 7, 9]:
            print(
                k,
                i,
                r["T"],
                events[i],
                c[i, 33:].round(3),
                dep[i, :, -3:].mean().round(3),
            )
    write(
        root / "Centinela.json", dict(hand=4305038, t=AXIS.tolist(), variants=results)
    )


if __name__ == "__main__":
    torch.set_num_threads(1)
    challenge(int(sys.argv[1]))

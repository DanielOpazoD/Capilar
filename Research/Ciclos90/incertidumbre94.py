"""¿El indicador de duda del 94 separa estimaciones precisas de imprecisas?"""

import numpy as np
from motor90 import ROOT, dataset, read, write, loadnets, inference
from r94 import regla
import torch


def measure():
    read(ROOT / "r95/Pares.json")
    rows, a = dataset(95)
    rr = [r for r in rows if r["idx"] is not None]
    out = inference(regla, loadnets(94), a)
    center, mode, median, caution, expected = regla.estimates(out)
    t = np.array([r["T"] or -1.0 for r in rr])
    err = abs(center - t)
    mask = t > 0

    def summary(g):
        if not g.any():
            return dict(n=0)
        return dict(
            n=int(g.sum()),
            estimated=float(expected[g].mean()),
            mae=float(err[g].mean()),
            hit=int((err[g] < 0.5).sum()),
        )

    b = {}
    for name, m in [("all", mask), ("slow", t >= 6)]:
        b[name] = [
            summary(m & (expected >= lo) & (expected < hi))
            for lo, hi in [(0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, np.inf)]
        ]
    write(ROOT / "r95/Incertidumbre.json", b)
    print(b)


if __name__ == "__main__":
    torch.set_num_threads(3)
    measure()

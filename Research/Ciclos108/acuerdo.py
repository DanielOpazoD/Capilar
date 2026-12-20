"""Comparar el acuerdo a igual número de cifras en cada estrato. Solo diagnóstico."""

import numpy as np
from campo108 import read, write, ROOT
from motor108 import dataset, inference, fixed
from evidencia108 import clocks


def test(bank):
    path = ROOT / f"r{bank}"
    read(path / "Pares.json")
    rows, a = dataset(bank)
    y = np.array([r["T"] or -1 for r in rows if r["idx"] is not None])
    nets, p, module = fixed(111)
    out = inference(module, nets, a)
    u, x = module.signals(a, out)
    t = u["late"]
    s = u["peak"]
    seed = np.median(out[3][:, ::3, -1], 1)
    other = np.median(out[3][:, 1::3, -1], 1)
    joint = np.mean([module.predict(x, m) for m in p["models"]], 0)[:, 0]
    same = abs(t - s) < 0.25
    miss = abs(t - y) >= 0.5
    together = miss & (abs(s - y) >= 0.5)

    def summary(mask):
        return dict(
            n=int(mask.sum()),
            shared=int((mask & together).sum()),
            directMiss=int((mask & miss).sum()),
            peakMiss=int((mask & (abs(s - y) >= 0.5)).sum()),
            meanAbsoluteError=float(abs(t - y)[mask].mean()) if mask.any() else None,
        )

    result = {}
    for group, mask in [("all", y > 0), ("slow", y >= 6), ("agreed", (y > 0) & same)]:

        def top(score):
            keep = np.zeros(len(y), bool)
            for band in range(4):
                for high in (True, False):
                    idx = np.where(
                        mask
                        & (np.digitize(y, [4, 6, 8]) == band)
                        & ((u["quality"] >= 0) == high)
                    )[0]
                    # Misma mitad de las tomas por tiempo y calidad. Sin cambiar de reloj.
                    keep[idx[np.argsort(score[idx])[: len(idx) // 2]]] = True
            return summary(keep)

        result[group] = dict(
            total=summary(mask),
            rank=dict(
                agreement=top(abs(t - s)),
                uncertainty=top(u["risk"]),
                replicas=top(abs(seed - other)),
                model=top(joint),
            ),
        )
    write(path / "Acuerdo.json", result)
    print(bank, result["agreed"]["total"], flush=True)


if __name__ == "__main__":
    import torch, sys

    torch.set_num_threads(1)
    test(int(sys.argv[1]))

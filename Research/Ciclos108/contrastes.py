"""Comprobar qué cambia en las señales, al margen de la política de emisión."""

import sys
import numpy as np
import torch
from motor108 import fixed, predict, dataset, folder
from campo108 import truth, write, read
from evidencia108 import sigmoid


def inspect(k, bank):
    nets, _, _ = fixed(k)
    rr, a = dataset(bank)
    rows = [r for r in rr if r["idx"] is not None]
    _, clean = truth(bank, rows)
    x = a.x
    out = predict(nets, x)
    label = np.array([r["T"] or -1 for r in rows])
    pos = label > 0

    def metrics(out):
        z = sigmoid(out[0][:, :, -1]).mean(1)
        col = np.median(out[2], 1)
        region = (col - clean).reshape(len(x), 38, 13, 3)
        grad = region - region.mean(2, keepdims=True)
        t = np.median(out[3][:, :, -1], 1)
        err = abs(t - label)
        return dict(
            brier=float(((z - pos) ** 2).mean()),
            votes=int((z[pos] > 0.5).sum()),
            falseVotes=int((z[~pos] > 0.5).sum()),
            dateMAE=float(err[pos].mean()),
            slowMAE=float(err[label >= 6].mean()),
            dateHits=int((err[pos] < 0.5).sum()),
            colorMAE=float(abs(region).mean() * 16),
            gradientMAE=float(abs(grad).mean() * 16),
        )

    results = dict(
        n=len(x),
        crossings=int(pos.sum()),
        controls=int((~pos).sum()),
        total=metrics(out),
        families=[metrics([v[:, j : j + 3] for v in out]) for j in range(0, 12, 3)],
    )
    if k == 109:
        for side, block, group in [
            ("ring", slice(185, 192), 0),
            ("shaft", slice(178, 185), 3),
        ]:
            old = x[:12]
            new = old.copy()
            new[:, :, block] = np.roll(new[:, :, block], 1, 0) * 2
            sub = nets[group : group + 3]
            delta = max(
                float(abs(z - b).max())
                for z, b in zip(predict(sub, old), predict(sub, new))
            )
            assert delta == 0
            results[side + "MaxChange"] = delta
    if k == 110:
        for tag, order in [
            ("rotate", [0, 2, 3, 4, 1, 7, 8, 9, 10, 11, 12, 5, 6]),
            ("scramble", [8, 0, 5, 11, 6, 3, 10, 12, 2, 1, 7, 4, 9]),
            ("gray", list(range(13))),
        ]:
            xx = x.copy()
            data = x[:, :, 192:].reshape(len(x), 38, 13, 4)
            v = data[:, :, order, :].copy()
            if tag == "gray":
                v[:, :, :, :3] += (
                    np.sin(np.arange(38) * 0.28)[None, :, None, None]
                    * np.linspace(-0.15, 0.15, 13)[None, None, :, None]
                )
            xx[:, :, 192:] = v.reshape(len(x), 38, 52)
            other = predict(nets, xx)
            results[tag] = {
                j: v
                for j, v in metrics(other).items()
                if j not in ("colorMAE", "gradientMAE")
            }
    dest = folder(bank) / f"Contraste{k}.json"
    write(dest, results)
    print(bank, k, results["total"], flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    bank = int(sys.argv[1])
    read(folder(bank) / "Pares.json")
    for k in [109, 110, 111] if bank == 113 else [bank]:
        inspect(k, bank)

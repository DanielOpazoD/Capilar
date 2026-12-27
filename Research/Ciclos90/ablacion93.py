"""Comparar las dos variantes de 93 con las mismas entradas, con y sin invariancia."""

import numpy as np
import torch
from motor90 import ROOT, read, write, dataset, loadnets, inference
from reglas90 import prob
from r93 import regla


def run():
    read(ROOT / "r95/Pares.json")
    rr, a = dataset("estres")
    z, d, _, h, art = inference(regla, loadnets(93), a)
    by = {(r["seed"], r["slot"]): r["idx"] for r in rr}
    records = [r for r in rr if r["idx"] is not None]
    actual = np.array([r["slot"] // 2 for r in records])
    results = {}
    for name, u in [("invariant", slice(0, 3)), ("reference", slice(9, 12))]:
        p = prob(z[:, u])[:, :, 0].mean(1)
        opt = prob(art[:, u]).mean(1).argmax(1)
        dt = prob(h[:, u]).mean(1) @ (np.arange(38) * 0.25 + 0.5)
        summary = {}
        for k in (1, 2, 3):
            ij = [
                (by[s, j], by[s, j + k * 2])
                for s, j in by
                if j <= 1 and by[s, j] is not None and by[s, j + k * 2] is not None
            ]
            i, j = np.array(ij).T
            positive = np.array([records[z]["T"] is not None for z in i])
            summary[str(k)] = dict(
                pairs=len(ij),
                crossings=int(positive.sum()),
                deltaVote=float(np.abs(p[i] - p[j]).mean()),
                deltaDeficit=float(np.abs(d[i, u].mean(1) - d[j, u].mean(1)).mean()),
                deltaDate=float(np.abs(dt[i] - dt[j])[positive].mean()),
            )
        summary["correctIntervention"] = int((opt == actual).sum())
        summary["profiles"] = len(actual)
        summary["separation"] = float(
            p[[r["T"] is not None for r in records]].mean()
            - p[[r["T"] is None for r in records]].mean()
        )
        results[name] = summary
    write(ROOT / "r95/Ablacion.json", results)
    print(results)


if __name__ == "__main__":
    torch.set_num_threads(3)
    run()

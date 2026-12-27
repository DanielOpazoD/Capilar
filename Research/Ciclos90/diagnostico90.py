"""Separabilidad de los votos antes de decidir. Nunca se usa en la política."""

import csv, sys
from importlib import import_module
import numpy as np
import torch
from motor90 import dataset, loadnets, inference, ROOT, read, write
from reglas90 import prob


def separate(rr, p, comps):
    index = {(r["seed"], r["slot"]): r["idx"] for r in rr}
    data = {}
    for name, (pos, neg) in comps.items():
        pp = [
            (index[s, pos], index[s, neg])
            for s, k in index
            if k == pos and index[s, pos] is not None and index[s, neg] is not None
        ]
        i, j = np.array(pp).T
        delta = p[i] - p[j]
        data[name] = dict(
            n=len(pp),
            ordered=int((delta > 0).sum()),
            median=float(np.median(delta)),
            q10=float(np.quantile(delta, 0.1)),
            positive=float(p[i].mean()),
            negative=float(p[j].mean()),
        )
    return data


def measure(k):
    rr, a = dataset(k)
    study = k == 95
    if study:
        read(ROOT / "r95/Pares.json")
    if study:
        rs, b = dataset("estres")
    result = {}
    for j in range(90, 95) if study else [k]:
        mod = import_module(f"r{j}.regla")
        nets = loadnets(j)
        z, d, *_ = inference(mod, nets, a)
        p = prob(z)[:, :, 0].mean(1)
        stats = separate(
            rr, p, dict(short=(0, 1), long=(2, 3), glint=(2, 8), tint=(2, 9))
        )
        if study:
            z, d, *_ = inference(mod, nets, b)
            ps = prob(z)[:, :, 0].mean(1)
            stats.update(
                separate(
                    rs, ps, dict(clean=(0, 1), light=(2, 3), motion=(4, 5), both=(6, 7))
                )
            )
        result[j] = stats
        print(
            j, [(name, x["ordered"], x["n"]) for name, x in stats.items()], flush=True
        )
    write(ROOT / f"r{k}/Orden.json", result)
    if study:
        with (ROOT / "r95/Orden.csv").open("w") as f:
            w = csv.writer(f)
            w.writerow(
                [
                    "ciclo",
                    "comparación",
                    "pares",
                    "orden correcto",
                    "mediana diferencia",
                    "percentil 10",
                    "media positivo",
                    "media control",
                ]
            )
            for j, s in result.items():
                for name, v in s.items():
                    w.writerow([j, name, *v.values()])


if __name__ == "__main__":
    torch.set_num_threads(3)
    measure(int(sys.argv[1]))

"""Cambios y confusión óptica del modelo en el examen terminado."""

import sys
import numpy as np
import torch
from motor90 import ROOT, dataset, folder, loadnets, inference, read, write
from reglas90 import prob

sys.path.insert(0, str(ROOT / "auditoria"))
from medir import score
from importlib import import_module


def report(k):
    root = folder(k)
    _, a = dataset(k)
    rr = read(root / "Lecturas.json")
    z, d, *_ = inference(import_module(f"r{k}.regla"), loadnets(k), a)
    p = prob(z)[:, :, 0].mean(1)
    summary = {}
    for s in range(10):
        group = [r for r in rr if r["slot"] == s]
        ix = [r["idx"] for r in group if r["idx"] is not None]
        b = [score(r, r["base"]) for r in group]
        e = [score(r, r["event"]) for r in group]

        def stats(rows):
            return [sum(r[j] for r in rows) for j in ["valid", "hit", "fp"]]

        summary[s] = dict(
            previous=stats(b),
            current=stats(e),
            meanVote=float(p[ix].mean()),
            tail=float(d[ix, :, -2:].mean()),
            profiles=len(ix),
        )
        print(
            s,
            stats(b),
            stats(e),
            round(p[ix].mean(), 3),
            round(d[ix, :, -2:].mean(), 3),
        )
    for r in rr:
        b, e = (score(r, r[j]) for j in ["base", "event"])
        if b["fp"] or e["fp"] or b["hit"] != e["hit"]:
            print(r["slot"], r["key"], r["T"], b["t"], e["t"], r["reason"])
    write(root / "Errores.json", summary)


if __name__ == "__main__":
    torch.set_num_threads(3)
    report(int(sys.argv[1]))

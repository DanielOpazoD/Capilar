"""Contraste descriptivo en las mismas manos. No cambia la selección firmada."""

import csv
import sys

import torch

from campo96 import ROOT, read, sha, write
from motor96 import dataset, fixed, inference, CACHE
import numpy as np

sys.path.insert(0, str(ROOT / "auditoria"))
from medir import audit


def evaluate():
    torch.set_num_threads(1)
    folder = ROOT / "r101"
    closure = read(folder / "Cierre.json")
    assert closure["results"] == [
        sha(ROOT / f"r{i}/Pares.json") for i in range(96, 101)
    ]
    rr = read(folder / "Lecturas.json")
    _, a = dataset(101)
    result = {}
    sequences = []
    readers = {85: a.anchor}
    for k in [82, 85, 96, 97, 98, 99, 100]:
        if k == 82:
            values = a.origin
        elif k == 85:
            values = a.anchor
        else:
            nets, rule, mod = fixed(k)
            out = inference(mod, nets, a)
            values = mod.apply(a, readers[rule["previous"]], out, rule)[0]
            readers[k] = values
            np.savez(
                CACHE / "101" / f"temporal-{k}.npz",
                z=out[0],
                c=out[2],
                keys=np.array([r["key"] for r in rr if r["idx"] is not None]),
                stamp=sha(ROOT / f"r{k}/Sello.json"),
            )
        events = [values[r["idx"]] if r["idx"] is not None else r["origin"] for r in rr]
        if k == closure["champion"]:
            assert all(
                bool(r["event"]) == bool(e)
                and (not e or abs(r["event"]["t90"] - e["t90"]) < 1e-6)
                for r, e in zip(rr, events)
            )
        rows = [dict(r, base=r["origin"], event=e) for r, e in zip(rr, events)]
        q = audit(rows)
        m = q["global"]
        data = {name: m[name]["event"] for name in ["all", "fast", "slow", "long"]}
        data.update(
            newFPs=q["newFPs"],
            newVs85=q["newFPsAnchor"],
            pairs=m["paired"]["total"]["event"],
            slowPairs=m["paired"]["slow"]["event"],
        )
        result["82B" if k == 82 else str(k)] = data
        sequences.append(events)
        print(
            k,
            data["all"]["valid"],
            data["all"]["hit"],
            data["all"]["mae"],
            data["all"]["fp"],
            flush=True,
        )
    write(folder / "Comun.json", result)
    with (folder / "Comun.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["clave", "mano", "tipo", "T90_real", *result])
        for i, r in enumerate(rr):
            w.writerow(
                [
                    r["key"],
                    r["seed"],
                    r["mode"],
                    r["T"],
                    *((q[i] or {}).get("t90") for q in sequences),
                ]
            )


if __name__ == "__main__":
    evaluate()

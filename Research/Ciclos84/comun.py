"""Contraste descriptivo en las mismas manos. No cambia la selección firmada."""

import sys
import csv
import numpy as np
import torch
from cadena import run
from motor import observations
from datos import ROOT, CACHE, read, write, sha

sys.path.insert(0, str(ROOT / "auditoria"))
from medir import audit


def evaluate():
    torch.set_num_threads(3)
    folder = ROOT / "r89"
    closure = read(folder / "Cierre.json")
    assert closure["results"] == [sha(ROOT / f"r{i}/Pares.json") for i in range(84, 89)]
    rr = read(folder / "Lecturas.json")
    with np.load(CACHE / "89/perfiles.npz") as z:
        a = observations(rr, z["x"], z["v"], z["rgb"])
    result = {}
    sequences = []
    for k in [82, 83, 84, 85, 86, 87, 88]:
        if k == 82:
            values = a.origin
        elif k == 83:
            values = a.anchor
        else:
            values = run(k, a)[0]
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
            newVs83=q["newFPsAnchor"],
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

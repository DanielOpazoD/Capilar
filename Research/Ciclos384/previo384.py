"""Comprobar la reproducción de 382 en el desarrollo abierto."""

import csv
import json

import numpy as np
import torch
from inferir379 import predict
from politica380 import evaluate

from datos384 import HERE, W, Y


def prior():
    torch.set_num_threads(1)
    arr = np.load(Y / "features.npy", allow_pickle=False)
    old = json.loads((W / "pred.json").read_text())
    rows = json.loads((Y / "previos.json").read_text())
    ref = list(csv.DictReader((HERE.parent / "Ciclos378/Evaluacion382.csv").open()))
    assert len(old) == 6104 and len(arr) == 6944
    for r, b, s in zip(rows[6104:], predict(arr[6104:]), ref, strict=True):
        assert r["key"] == s["key"] and r["sha"] == s["sha"]
        v = evaluate(r["old"], r["m"], r["p"], r["e"], r["f"], b)[0]["final"]
        assert bool(v) == bool(s["final_side"])
        if v:
            assert (
                v["side"] == int(s["final_side"])
                and abs((v["t"] or 0) - float(s["final_t"] or 0)) < 1e-4
            )
        for a in b.values():
            del a["density"], a["d"]
        old.append(b)
    (Y / "prior.json").write_text(json.dumps(old, allow_nan=False))
    print(len(old))


if __name__ == "__main__":
    prior()

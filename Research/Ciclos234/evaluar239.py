"""El lector recibe observaciones sin identificar las manos. El evaluador enlaza la verdad después."""

import numpy as np
import torch
from rutas234 import ROOT, T, read, write
from preparar239 import BANKS, ARCHIVE
from lector238 import batch, FIXED
from sello238 import verify


def evaluate(label):
    prefix = "N" if label in BANKS else "R"
    file = ROOT / f"{prefix}{label}.json"
    if file.exists():
        raise FileExistsError(file)
    verify()
    with np.load(T / "base" / f"{label}.npz") as obs:
        a = dict(obs)
    pred = batch(a)
    meta = read(T / "base" / f"{label}.json")
    for r in meta:
        i = r.pop("index")
        if i is None:
            r.update(dict.fromkeys(["238", *FIXED]), route238="sin seguimiento")
        else:
            assert a["c"][i] == bool(r["220"]) and a["admitted"][i] == bool(r["232"])
            row = pred[i]
            if label not in BANKS:
                row = {k: v for k, v in row.items() if k in ("238", *FIXED, "route238")}
            r.update(row)
    verify()
    write(file, meta)
    print(label, len(meta), flush=True)


if __name__ == "__main__":
    import sys

    torch.set_num_threads(1)
    for name in sys.argv[1:]:
        for group in ARCHIVE if name == "archivo" else [name]:
            evaluate(group)

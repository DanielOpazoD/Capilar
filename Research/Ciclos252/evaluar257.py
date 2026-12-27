"""Unir observaciones con etiquetas solo tras cerrar las decisiones."""

import numpy as np
from rutas252 import ROOT, PRIOR, read, write, T
from preparar257 import ARCHIVE, TRIAL, EXTRA
from lector256 import batch
from sello256 import verify


def evaluate(k):
    out = ROOT / "lecturas" / (k + ".json")
    if out.exists():
        raise FileExistsError(out)
    src = T / "entradas"
    a = dict(np.load(src / (k + ".npz")))
    pred = batch(a)
    records = read(src / (k + ".json"))
    if k in ARCHIVE:
        historical = read(
            PRIOR / "Extra.json"
            if k == "Zestres"
            else PRIOR / "lecturas" / (k + ".json")
        )
        assert len(historical) == len(records)
    for j, r in enumerate(records):
        i = r.pop("index")
        if i is None:
            assert r["244"] is None
            r.update({"250": None, "256": None, "via": "sin seguimiento"})
        else:
            assert bool(r["244"]) == a["admitted"][i]
            r.update(pred[i])
        if k in ARCHIVE:
            prev = historical[j]
            assert all(prev[v] == r[v] for v in ("key", "T", "seed", "244"))
            assert bool(prev["250"]) == bool(r["250"])
            if r["250"]:
                assert abs(prev["250"]["t90"] - r["250"]["t90"]) < 0.001
            if not (r["250"] or r["256"]):
                r.pop("scores", None)
    verify()
    out.parent.mkdir(exist_ok=True)
    write(out, records)
    print(k, len(records), flush=True)


if __name__ == "__main__":
    import torch, sys

    torch.set_num_threads(1)
    verify()
    for arg in sys.argv[1:]:
        for k in (
            ARCHIVE
            if arg == "archivo"
            else TRIAL + [EXTRA]
            if arg == "nuevo"
            else [arg]
        ):
            evaluate(k)

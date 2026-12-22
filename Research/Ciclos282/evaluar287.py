"""Unir observaciones con etiquetas solo tras cerrar las decisiones."""

import numpy as np
from rutas282 import ROOT, PRIOR, read, write
from reticula282 import ARCHIVE, TRIAL, EXTRA, raw, matrix
from lector286 import batch
from sello286 import verify


def evaluate(k):
    out = ROOT / "lecturas" / (k + ".json")
    if out.exists():
        raise FileExistsError(out)
    src = matrix(k)
    a = dict(np.load(src / (k + ".npz")))
    traces = {} if k not in ARCHIVE else None
    pred = batch(a, raw(k), traces)
    if traces is not None:
        # Las curvas se guardan solo una vez tomada la decisión. Su eje es la retirada estimada.
        for i, u in enumerate(pred):
            u["curves"] = {
                name: np.rint((1 - v[i]) * 10000).astype(int).tolist()
                for name, v in traces.items()
            }
            u["origin"] = float(a["start"][i])
    records = read(src / (k + ".json"))
    if k in ARCHIVE:
        historical = read(PRIOR / "lecturas" / (k + ".json"))
        assert len(historical) == len(records)
    for j, r in enumerate(records):
        i = r.pop("index")
        if i is None:
            assert r["244"] is None
            r.update(
                {
                    "256": None,
                    "262": None,
                    "264": None,
                    "268": None,
                    "274": None,
                    "280": None,
                    "286": None,
                    "via": "sin seguimiento",
                }
            )
        else:
            assert bool(r["244"]) == a["admitted"][i]
            r.update(pred[i])
        if k in ARCHIVE:
            prev = historical[j]
            assert all(prev[v] == r[v] for v in ("key", "T", "seed", "244"))
            for key in ["256", "262", "264", "268", "274", "280"]:
                assert bool(prev[key]) == bool(r[key])
                if r[key]:
                    assert abs(prev[key]["t90"] - r[key]["t90"]) < 0.001
            assert bool(r["264"]) == bool(prev["256"] and prev["262"])
            if not any(r[v] for v in ["256", "262", "268", "274", "280", "286"]):
                r.pop("scores", None)
                r.pop("retro", None)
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

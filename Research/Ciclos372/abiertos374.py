"""Preparar evidencia para los 5.264 casos abiertos. Sin dependencia de las nuevas manos."""

import csv
import json

import numpy as np
import torch
from explorar368 import read
from intermedio368 import compare, input_cache, verify_cache
from perfiles366 import NEWNAMES, TAGS, B
from revision370 import verify

from inferencia374 import HERE, batch, legacy

W = B.parent / "ciclos372"


def open_batches():
    for tag in TAGS + NEWNAMES:
        verify_cache(tag)
        yield read(tag), input_cache(tag)
    for tag in NEWNAMES:
        d = B / "repeticion"
        rr = json.loads((d / "prueba" / f"salida_{tag}.json").read_text())
        folder = d if tag == "estres" else d / "prueba"
        table = json.loads((folder / f"tabla_{tag}.json").read_text())
        with np.load(folder / f"inputs_{tag}.npz", allow_pickle=False) as f:
            inputs = {k: (f[k + "_x"], f[k + "_v"]) for k in ("std", "minus", "plus")}
        for a, b, v in zip(rr, table, inputs["std"][1], strict=True):
            assert (
                a["key"] == b["key"]
                and a["sha"] == b["sha"]
                and abs(a["m"]["clock"] - v[0]) < 1e-4
            )
        yield rr, inputs


def simplify(r, f):
    old, e, reason, rev = legacy(r)
    item = {
        k: r.get(k)
        for k in (
            "key",
            "sha",
            "seed",
            "T",
            "case",
            "start",
            "tag",
            "light",
            "band",
            "family",
            "m",
            "p",
            "latent",
        )
    }
    return dict(item, old=old, e=e, reason=reason, rev=rev, f=f)


def main():
    verify()
    torch.set_num_threads(1)
    previous = {}
    for name in ("Evaluacion370", "Confirmacion370R"):
        with (HERE.parent / "Ciclos366" / f"{name}.csv").open() as file:
            previous.update({r["key"]: r for r in csv.DictReader(file)})
    rows = []
    for rr, inputs in open_batches():
        for r, f in zip(rr, batch(inputs), strict=True):
            item = simplify(r, f)
            ref = previous[r["key"]]
            assert r["sha"] == ref["sha"]
            for k in ("base", "principal", "candidato", "revisada"):
                if k + "_side" in ref:
                    compare(item["old"][k], ref, k)
            rows.append(item)
        print(len(rows), flush=True)
    assert len(rows) == len(previous) == 5264
    (W / "abiertos.json").write_text(json.dumps(rows, allow_nan=False))


if __name__ == "__main__":
    main()

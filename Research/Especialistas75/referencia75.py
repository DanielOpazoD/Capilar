"""Reconstituir las decisiones originales sin llamar al candidato de 75."""

import csv
import os
import sys
from unittest.mock import patch

import numpy as np
import torch
from capas66 import save, sha

from bancos75 import HOME, NEW  # isort: skip
import base74
import lecturas74
from banco74 import HERE as PREVIOUS
from banco74 import HOME as OLD
from base74 import DEV, read
from evaluar_b74 import rerun
from inferir74 import load
from politica_b74 import verify
from preparar73 import BANKS

from luces75 import ROOT, tasks

PRIOR = (*base74.PAST, "historico", *base74.NEW, "confirmacion")
CACHE = HOME / "referencia"
NAMES = ("reto", "temprana")


def light(group):
    for g, _, seed, mode in tasks():
        if g != group:
            continue
        path = ROOT / f"{seed}-{mode}.json"
        r = read(path)
        assert r["group"] == g and r["seed"] == seed and r["mode"] == mode
        yield (
            r,
            np.load(path.with_suffix(".npy"), allow_pickle=False) if r["x"] else None,
        )


def rebuild(g, models, prior):
    root = HOME if g in NEW else OLD
    rows = []
    values = []

    def add(r, x):
        # La curva de 74 ya intervino en su propia decisión. Conservar solo el resumen.
        z = {
            k: r[k]
            for k in (
                "key",
                "name",
                "group",
                "seed",
                "start",
                "T",
                "mode",
                "case",
                "glove",
                "event",
                "q",
                "x",
            )
        }
        if z["x"] is not None:
            z["x"] = {
                k: v for k, v in z["x"].items() if k not in ("survival", "deficit")
            }
            assert x is not None
            z["index"] = len(values)
            values.append(x)
        else:
            assert x is None
        rows.append(z)

    with patch.object(base74, "HOME", root), patch.object(lecturas74, "HOME", root):
        for name in BANKS[g][1]:
            with np.load(
                base74.path(g, name).with_suffix(".npz"), allow_pickle=False
            ) as f:
                arrays = dict(zip(f["keys"], f["x"], strict=True))
            for r in rerun(g, name, models):
                if g not in NEW:
                    s = prior[g, name, r["key"]]
                    assert bool(s["74_seconds"]) == bool(r["event"])
                    if r["event"]:
                        assert abs(float(s["74_seconds"]) - r["event"]["t90"]) < 1.0e-6
                        assert float(s["at"]) == r["event"]["at"]
                add(r, arrays.pop(r["key"], None))
            assert not arrays
    for r, x in light(g):
        add(r, x)
    assert len({(r["name"], r["key"]) for r in rows}) == len(rows)
    a = CACHE / (g + ".npy")
    np.save(a, np.array(values, dtype="e"), allow_pickle=False)
    save(CACHE / (g + ".json"), dict(rows=rows, digest=sha(a)))
    print(g, len(rows), len(values), flush=True)


def get(g):
    d = read(CACHE / (g + ".json"))
    a = CACHE / (g + ".npy")
    assert sha(a) == d["digest"]
    return d["rows"], np.load(a, allow_pickle=False)


if __name__ == "__main__":
    verify()
    CACHE.mkdir(exist_ok=True)
    torch.set_num_threads(int(os.getenv("TORCH_THREADS", "2")))
    models = load()
    with (PREVIOUS / "ComparacionB.csv").open() as f:
        prior = {(r["group"], r["name"], r["key"]): r for r in csv.DictReader(f)}
    for g in sys.argv[1:] or (*DEV, *PRIOR, *NEW):
        rebuild(g, models, prior)

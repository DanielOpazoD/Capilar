"""Preparar la referencia congelada de 71 y el contraste con 72B por identidad."""

import sys
from unittest.mock import patch

import lotes72 as l
import numpy as np
import torch
from capas66 import save, sha
from inferir72 import load
from lotes72 import DEV, LEGACY
from politica72 import checked, decide
from politica_b72 import certify, verify
from robustez72 import compute
from senales72 import describe

from banco73 import ROOT

REFERENCE = ROOT.parent / "r72"
NAMES = ("examen", "replica", "reto")
BANKS = {
    "desarrollo": (REFERENCE, DEV),
    "control": (ROOT / "control", NAMES),
    "historico": (REFERENCE, LEGACY),
    "inicial": (REFERENCE, NAMES),
    "segunda": (REFERENCE / "confirmacion", NAMES),
    "examen": (ROOT, NAMES),
    "repite": (ROOT / "repite", NAMES),
}


def source(group, name):
    return BANKS[group][0] / ("lectura-" + name + ".npz")


def meta(group, name):
    return ROOT / "tablas" / (group + "-" + name + ".json")


def prepare(group, name, models, cfg):
    with patch.object(l, "ROOT", BANKS[group][0]):
        rows = []
        cases = {}
        for r, b, p, h in l.table(name):
            v, s = p.get("reference"), p.get("signal")
            event = None
            a = describe(v, s, p["trial"], h) if h else None
            if h and not b:
                event = decide(v, s, p["trial"], h, cfg)[0]
            k = r["key"]
            if event:
                cases[k] = a
            row = {
                m: r.get(m)
                for m in (
                    "key",
                    "T",
                    "seed",
                    "start",
                    "case",
                    "mode",
                    "glove",
                    "law",
                    "condition",
                    "sha",
                )
            }
            rows.append(
                dict(
                    row,
                    old=b,
                    alternative=event or b,
                    startFound=v["start"] if v else None,
                    features=a,
                )
            )
        with np.load(source(group, name), allow_pickle=False) as f:
            keys = f["keys"].tolist()
            raw = f["x"]
        assert set(keys) == {r["key"] for r in rows if r["features"]}
        checks = compute(
            models, [(k, x) for k, x in zip(keys, raw, strict=True) if k in cases]
        )
        for r in rows:
            k = r["key"]
            if k in checks and certify(cases[k], checks[k]):
                r["alternative"] = None
        save(meta(group, name), dict(rows=rows, source=sha(source(group, name))))
        print(group, name, len(rows), len(keys), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(2)
    verify()
    cfg = checked()
    models = load()
    (ROOT / "tablas").mkdir(exist_ok=True)
    for g in sys.argv[1:]:
        for name in BANKS[g][1]:
            if not meta(g, name).exists():
                prepare(g, name, models, cfg)

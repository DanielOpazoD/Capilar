"""Comprobación opcional del entorno de lectura con películas históricas de 388."""

import json
import os
from functools import lru_cache
from hashlib import sha256
from unittest.mock import patch

import cv2
import numpy as np
import torch

from banco390 import ROOT
from cuadros390 import reuse

HISTORY = ROOT.parents[1] / "ciclos384" / "banco"


def compare_cpu():
    from atlas80 import tracker
    from optica342 import capture
    from previo80 import engine

    assert os.environ["DEVICE67"] == "cpu"
    assert str(next(tracker()[0].parameters()).device) == "cpu"
    assert str(next(engine().tracker[0].parameters()).device) == "cpu"
    rows = {}
    for p in sorted((HISTORY / "fotos").glob("*.npz"))[:4]:
        q = HISTORY / "clips" / (p.stem + ".mp4")
        m = capture(q)
        with np.load(p, allow_pickle=False) as x:
            assert sha256(q.read_bytes()).hexdigest() == x["sha"].item()
            rows[p.stem] = {
                k: float(np.max(abs(x[k] - m[k])))
                for k in ("raw", "ref", "center", "start")
            }
    assert len(rows) == 4
    return rows


def compare_cache():
    import lector334r
    import local142

    keys = []
    for p in sorted((HISTORY / "clips").glob("*.mp4"))[:5]:
        with (
            reuse(),
            patch.object(
                local142, "registered", lru_cache(maxsize=1)(local142.registered)
            ),
        ):
            z = lector334r.analyze(p)
            ref = json.loads((HISTORY / "base" / f"{p.stem}.json").read_text())
            assert sha256(p.read_bytes()).hexdigest() == ref["sha"]
            assert ref["side"] == z["side"] and ref["route"] == z["route"]
            assert ref["base"] == z["334"] and ref["prior"] == z["244"]
            keys.append(p.stem)
    assert len(keys) == 5
    return keys


if __name__ == "__main__":
    import sys

    if not __debug__:
        raise ValueError("Se requieren aserciones")
    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    result = {"cpu": compare_cpu, "cache": compare_cache}[sys.argv[1]]()
    print(json.dumps(result, indent=2, allow_nan=False))

"""Unir resultados solo después de inferencia y conservar las decisiones por identidad."""

import numpy as np
from capas66 import sha
from preparar73 import BANKS

from banco74 import HERE
from base74 import path, read
from evidencia74 import signal
from lecturas74 import output


def records(group, name):
    p = path(group, name)
    with np.load(output(group, name), allow_pickle=False) as f:
        assert f["src"].item() == sha(p.with_suffix(".npz"))
        assert f["weights"].item() == sha(HERE / "Entrenamiento.json")
        features = {}
        if len(f["keys"]):
            arrays = [
                f[k] for k in ("keys", "current", "progress", "spectrum", "stress")
            ]
            for key, *obs in zip(*arrays, strict=True):
                features[str(key)] = signal(*obs)
    for r in read(p):
        a = features.pop(r["key"], None)
        assert not a or r["q"]
        yield dict(r, x=a)
    assert not features


def cohort(groups):
    for g in groups:
        for name in BANKS[g][1]:
            yield from records(g, name)

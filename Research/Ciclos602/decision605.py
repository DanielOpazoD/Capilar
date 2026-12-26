"""El criterio solo ve señales de la toma, sus cuatro grupos de redes y el experto."""

import json
from functools import lru_cache

import numpy as np

from datos602 import HERE, WORK


def cached(name):
    with np.load(WORK / (name + "_ref.npz")) as f:
        ref = dict(f)
    return (
        ref,
        np.load(WORK / (name + "_risk.npy")),
        np.load(WORK / (name + "_arbol.npy")),
    )


@lru_cache(None)
def rules():
    return json.loads((HERE / "Criterio605.json").read_text())


def signals(ref, z, p, rule):
    a = np.average(z.mean(2), axis=1, weights=rule["mix"])
    clock = ref["net"] + rule["amount"] * a[:, 7]
    late = a[:, 5]
    # No confundir certeza de presencia de tejido con exactitud del reloj.
    evidence = (a[:, 0] + a[:, 6]) / 2
    score = (
        evidence * (1 - rule["tree"])
        + p * rule["tree"]
        - rule["late"] * late
        - rule["scale"] * a[:, 8]
    )
    valid = ref["base"] & (clock <= 8.0) & (clock > 0.0)
    return clock, score, valid, a


def decide(ref, z, p, rule):
    clock, score, valid, _ = signals(ref, z, p, rule)
    return np.where(valid & (score > rule["cut"]), clock, np.nan)

"""Concordancia entre relojes y corrección del tiempo a partir de una sola toma."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

from selector630 import _inputs, _walk, design, refine

FIELDS = (
    "t",
    "dt",
    "sigma",
    "score",
    "worst",
    "mixed",
    "late",
    "rest",
    "remain",
    "maxRest",
    "maxDef",
    "first",
    "last",
    "light",
    "camera",
    "disagreement",
    "phaseU",
    "closure",
    "axis",
)


def features(a, f, g):
    a, f, valid = _inputs(a, f)
    if any(np.shape(g[k]) != valid.shape for k in (*FIELDS, "ok")):
        raise ValueError("El espectro no corresponde a las tomas")
    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        old = design(a, f)
        good = np.isfinite(old).all(1)
        # Ninguna escala se estima con el resto del lote.
        u, delta = refine(np.where(good[:, None], old, 0.0))
        time = old[:, 54] + delta
        t = g["t"]
        x = np.column_stack(
            [
                old,
                u,
                delta,
                time,
                *(g[k] for k in FIELDS),
                t - time,
                t - f["t"],
                t - a["est"],
                g["remain"] - g["rest"],
                g["remain"] - f["remain"],
                g["remain"] - a["prior"],
                g["score"] - f["score"],
                g["mixed"] - f["mixed"],
                abs(t - time),
                abs(t - f["t"]),
                abs(g["remain"] - a["prior"]),
                abs(g["light"]),
                abs(g["remain"] - f["remain"]),
                g["phaseU"] - f["phaseDev"],
            ]
        )
    valid &= g["ok"] & good & np.isfinite(x).all(1)
    return x, valid


@lru_cache(None)
def fitted():
    doc = json.loads(Path(__file__).with_name("Pesos632.json").read_text())
    if doc["version"] != 632 or doc["fields"] != list(FIELDS):
        raise ValueError("Esquema de fusión incompatible")

    def convert(tree):
        return (
            float(tree["base"]),
            int(tree["depth"]),
            *(np.asarray(tree[k], dtype=np.int32) for k in ("root", "feat", "l", "r")),
            np.asarray(tree["cut"]),
        )

    return tuple(map(convert, doc["trees"]))


def compute(a, f, g):
    x, valid = features(a, f, g)
    times, confidence, residual = (np.full(len(x), np.nan) for _ in range(3))
    cls, bias = fitted()
    use = np.flatnonzero(valid)
    for i in range(0, len(use), 512):
        ix = use[i : i + 512]
        confidence[ix] = _walk(x[ix], cls)
        residual[ix] = _walk(x[ix], bias)
    # El nuevo reloj nunca consulta el instante real ni la condición de luz.
    t = x[:, 66]
    dt = np.clip(g["t"] - t, -0.70, 0.70)
    times[use] = (t + 0.45 * dt + residual.clip(-0.25, 0.25))[use]
    return times, confidence, x[:, 64], valid

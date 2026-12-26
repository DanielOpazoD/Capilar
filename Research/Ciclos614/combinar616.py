"""Estimar en cuánto corregir el tiempo y si hay respaldo para publicar una cifra."""

import json
from functools import lru_cache

import numpy as np
from decision611 import correction

from inferir616 import HERE


def predictors(t, s, old, new):
    base, prior = correction(t, s, old)
    dt = new["t"] - base
    dc = new["t"] - old["time"]
    ds = new["t"] - new["mode"]
    # Predictores del desacuerdo independientes de cualquier identificador de cámara.
    motion = new["motion"].clip(0, 0.6)
    quality = np.column_stack(
        (
            np.ones_like(t),
            base / 8,
            (base - 7).clip(0, 1),
            new["scale"].clip(max=0.6),
            new["dt"].clip(max=0.6),
            new["uncertainty"].clip(max=0.15),
            abs(ds).clip(max=0.5),
            old["sd"].clip(max=0.5),
            old["uncertainty"].clip(max=0.1),
            new["rs"].clip(max=0.5),
            motion,
            abs(dt).clip(max=0.5),
        )
    )
    offsets = np.column_stack((dt, dc, ds)).clip(-0.45, 0.45)
    clocks = np.column_stack(
        (quality, (offsets[:, :, None] * quality[:, None]).reshape(len(t), -1))
    )
    evidence = np.column_stack(
        (
            prior,
            s,
            base,
            abs(dt),
            abs(dc),
            abs(ds),
            new["scale"],
            new["dt"],
            new["tissue"],
            new["support"],
            new["mixed"],
            new["late"],
            new["worst"],
            new["spread"],
            new["residual"],
            new["offaxis"],
            new["uncertainty"],
            new["initial"],
            new["final"],
            new["prior"],
            new["r0"],
            new["rs"],
            new["angle"],
            motion,
            new["drift"],
            old["score"],
            old["mixed"],
            old["residual"],
            old["uncertainty"],
            old["sd"],
            old["late"],
            abs(new["residual"] + old["residual"] - 1),
            abs(new["initial"] - new["final"]),
        )
    )
    return base, np.nan_to_num(clocks), np.nan_to_num(evidence)


@lru_cache(None)
def weights():
    return json.loads((HERE / "Pesos616.json").read_text())


def combine(t, s, old, new, w=None):
    if w is None:
        w = weights()
    ref, clocks, x = predictors(t, s, old, new)
    delta = (clocks @ w["clock"]).clip(-0.25, 0.25)
    confidence = ((x - w["center"]) / w["std"]).clip(-6, 6) @ w["classifier"] + w[
        "bias"
    ]
    return ref + delta, confidence

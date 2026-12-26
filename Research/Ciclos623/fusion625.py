"""Predictores visibles, sin etiquetas ni identificadores en la lectura."""

import json
from functools import lru_cache

import numpy as np

from referencia625 import HERE


def predictors(a, f):
    clock = a["clock"]
    anchor = np.where(np.isfinite(clock), clock, a["before"])
    shifted = anchor - a["before"]
    offset = f["t"] - anchor
    with_spatial = f["t"] - a["est"]
    with_phase = f["t"] - a["oldTime"]
    motion = a["motion"].clip(0, 1)
    quality = np.column_stack(
        (
            np.ones_like(anchor),
            anchor / 8,
            np.maximum(0, anchor - 7),
            f["scale"].clip(0, 0.6),
            f["dt"].clip(0, 0.6),
            f["phaseDev"].clip(0, 0.15),
            a["scale"].clip(0, 0.6),
            a["shift"].clip(0, 0.6),
            motion,
            shifted.clip(0, 0.3),
            abs(offset).clip(max=0.6),
            np.tanh(f["adaptive"] * 0.25),
            f["camPower"].clip(0, 0.4),
            f["camNear"].clip(-0.3, 0.3),
            f["camU"].clip(0, 0.2),
            f["closure"].clip(0, 0.25),
        )
    )
    # La magnitud y la dirección del ajuste dependen de la evidencia de cámara.
    deltas = np.column_stack((offset, with_spatial, with_phase, shifted)).clip(
        -0.65, 0.65
    )
    regression = np.column_stack(
        (quality, (deltas[:, :, None] * quality[:, None]).reshape(len(anchor), -1))
    )
    evidence = np.column_stack(
        (
            a["s"],
            a["rank"],
            a["score"],
            a["support"],
            a["minSupport"],
            a["mixed"],
            a["oldMixed"],
            a["predResidual"],
            a["oldResidual"],
            a["prior"],
            a["amp"],
            a["sd"],
            a["shift"],
            a["scale"],
            motion,
            a["spread"],
            anchor,
            shifted,
            abs(offset),
            abs(with_phase),
            abs(with_spatial),
            abs(f["mode"] - f["t"]),
            f["t"],
            f["dt"],
            f["scale"],
            f["score"],
            f["worst"],
            f["spread"],
            f["tissue"],
            f["mixed"],
            f["late"],
            f["adaptive"],
            f["rest"],
            f["phaseDev"],
            f["first"],
            f["end"],
            f["remain"],
            f["strength"],
            f["tissueU"],
            f["envU"],
            f["camU"],
            f["mismatch"],
            f["closure"],
            f["envPower"],
            f["envNear"],
            f["camPower"],
            f["camNear"],
            f["camDrift"],
            f["peak"],
            abs(a["oldResidual"] - f["rest"]),
            abs(f["remain"] - f["rest"]),
            np.minimum(f["worst"], a["minSupport"]),
            np.maximum(f["mixed"], a["oldMixed"]),
        )
    )
    return anchor, np.nan_to_num(regression), np.nan_to_num(evidence)


@lru_cache(None)
def weights():
    return json.loads((HERE / "Pesos625.json").read_text())


def estimate(a, f, w=None):
    if w is None:
        w = weights()
    t, design, signal = predictors(a, f)
    delta = (design @ w["beta"]).clip(-0.35, 0.35)
    score = ((signal - w["mean"]) / w["scale"]).clip(-5, 5) @ w["logit"] + w[
        "intercept"
    ]
    return t + delta, score

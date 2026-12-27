"""Riesgo de confundir una recuperación incompleta y ajuste temporal por toma."""

import json
from functools import lru_cache
from pathlib import Path

import decision648
import decision657
import fusion656
import numpy as np
import perfil656
from selector630 import _walk

import color660
import inferir661

WEIGHTS = Path(__file__).with_name("Pesos662.json")
KEYS = (
    "score mixed vote t prior c u",
    "score vote rival t",
    "score vote rival t",
    "score worst mixed dt sigma maxPost peak t at8 slope closure sensor cos",
    "score worst mixed dt t remain axis",
    "t score simpleScore scale envPower camPower envNear camNear envU camU closure",
    "score worst t dt peak maxDef maxRest gap turn phase post8 maxPost mix",
    "score worst t dt peak maxDef maxRest gap turn phase post8 maxPost mix fixedTime fixedEnd fixedSlope fixedWorst spatialEnd normalEnd uncertaintyEnd lightEnd",
)
PHYSICAL = [
    "orthExcess",
    "orthLate",
    "orthStep",
    "preNoise",
    "noise_end",
    "noise_cross",
    "radialEnd",
    "amplitude",
    "linear_orthNoise",
    "linear_hingeNoise",
    "quad_orth",
    "quad_hinge",
    "linear_late",
    "noise_rebound",
    "ringDisagreement",
    "rgEnd",
    "bgEnd",
    "greenEnd",
]


def evidence(a, f, g, h, k, s, u, r):
    d, prev, b641, alt, j, ok = decision648.evidence(a, f, g, h, k, s)
    old = decision648.decide(h, k, d, prev, b641, alt, j, ok)["648S"]
    m = fusion656.compute(f, g, h, d, k, j, u, r)
    prior = decision657.combine(old, prev, b641, ok, d, h, k, j, alt, u, m, r)["657P"]
    return d, j, m, prev, b641, old, prior, ok


def design(f, g, h, d, k, j, u, r, m, v, c):
    n = len(d["t"])
    if (
        r.shape != (n, len(perfil656.FIELDS))
        or c.shape != (n, len(color660.FIELDS))
        or v["ok"].dtype.kind != "b"
    ):
        raise ValueError("Dimensiones de la lectura")
    data = [
        src[col]
        for src, fields in zip((d, j, m, h, g, f, k, u), KEYS, strict=True)
        for col in fields.split()
    ]
    data.extend(v[col] for col in inferir661.FIELDS)
    if any(np.shape(y) != (n,) for y in data):
        raise ValueError("Una fila por toma")
    physical = r[:, [perfil656.FIELDS.index(k) for k in PHYSICAL]]
    # El selector cromático se ajustó con algunas de las mismas tomas.
    # Para la clasificación solo se emplean observables previos a ese ajuste.
    raw = c[:, : len(color660.OBS)]

    def color(key):
        return raw[:, color660.OBS.index(key)]

    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        times = np.column_stack([src["t"] for src in (d, j, m, k, u, h)])
        center = 0.30 * d["t"] + 0.28 * j["t"] + 0.42 * m["t"]
        delta = [
            v["t"] - center,
            v["t"] - u["t"],
            v["t"] - m["t"],
            v["t"] - k["t"],
            v["t"] - h["t"],
            u["t"] - k["t"],
            v["p8"] - h["at8"],
            v["pEnd"] - v["p8"],
            color("old_time") - center,
            color("new_time") - center,
            color("old_time") - color("new_time"),
            color("old_end") - color("new_end"),
            color("old_axis8") - color("new_axis8"),
            1 - v["pEnd"] - color("old_end"),
            1 - v["haltEnd"] - color("old_end"),
            1 - v["pEnd"] - color("new_end"),
            1 - v["haltEnd"] - color("new_end"),
            color("patch_end") - color("old_end"),
            color("patch_end") - color("new_end"),
            u["mix"] - k["mix"],
            u["peak"] - k["peak"],
        ]
        x = np.column_stack(
            [
                *data,
                *delta,
                *map(abs, delta),
                times.std(1),
                np.ptp(times, axis=1),
                physical,
                raw,
            ]
        )
    valid = (
        d["valid"]
        & j["valid"]
        & m["valid"]
        & v["ok"]
        & np.isfinite(x).all(1)
        & np.isfinite(c).all(1)
    )
    return x, center, valid


def load_observations(bank):
    from banco660 import WORK

    with np.load(WORK / f"{bank}_661.npz", allow_pickle=False) as p:
        v = {k: p[k] for k in (*inferir661.FIELDS, "ok")}
    return v, np.load(WORK / f"{bank}_color.npy", allow_pickle=False)


@lru_cache(None)
def parameters():
    data = json.loads(WEIGHTS.read_bytes())
    if (
        data["version"] != 662
        or tuple(data["physical"]) != tuple(PHYSICAL)
        or tuple(data["color"]) != color660.OBS
        or tuple(data["neural"]) != inferir661.FIELDS
        or tuple(data["keys"]) != KEYS
        or len(data["trees"]) != 4
    ):
        raise ValueError("Modelo de contraste desconocido")

    def tree(row):
        return (
            float(row["base"]),
            int(row["depth"]),
            *(np.asarray(row[k], dtype=np.int32) for k in ("root", "feat", "l", "r")),
            np.asarray(row["cut"]),
        )

    return [tree(row) for row in data["trees"]], tuple(
        np.asarray(data[k]) for k in ("center", "scale", "vote")
    )


def compute(f, g, h, d, k, j, u, r, m, v, c):
    x, t, valid = design(f, g, h, d, k, j, u, r, m, v, c)
    trees, (mu, scale, w) = parameters()
    if x.shape[1] != len(mu):
        raise ValueError("Faltan variables")
    score, choice, rival, hard, delta = [np.full(len(t), np.nan) for _ in range(5)]
    use = np.flatnonzero(valid)
    for i in range(0, len(use), 512):
        ix = use[i : i + 512]
        block = x[ix]
        score[ix], rival[ix], hard[ix], delta[ix] = [_walk(block, b) for b in trees]
        choice[ix] = ((block - mu) / scale).clip(-4, 4) @ w
    return {
        "valid": valid,
        "t": t + delta.clip(-0.4, 0.4),
        "score": score,
        "vote": choice,
        "rival": rival,
        "hard": hard,
    }

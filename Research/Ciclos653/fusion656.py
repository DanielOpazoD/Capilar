"""Combina el campo cromático estimado y contrastes físicos en una única toma."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from fusion647 import KEYS as PREVIOUS
from selector630 import _walk

from perfil656 import FIELDS

KEYS = (
    *PREVIOUS,
    "score vote rival t",
    PREVIOUS[-1]
    + " fixedTime fixed8 fixedEnd fixedWorst fixedSlope axialEnd spatial8 spatialEnd uncertainty uncertaintyEnd fixedEnergy normalEnd normalMiddle rgError rgTail lightChange lightEnd fixedTurn",
)
WEIGHTS = Path(__file__).with_name("Pesos656.json")


def design(f, g, h, d, k, j, u, r):
    n = len(d["t"])
    if r.shape != (n, len(FIELDS)) or np.asarray(u["ok"]).dtype.kind != "b":
        raise ValueError("Dimensiones o validez del campo de color")
    all_fields = [
        source[col]
        for source, names in zip((d, h, g, f, k, j, u), KEYS, strict=True)
        for col in names.split()
    ]
    if any(np.shape(v) != (n,) for v in all_fields):
        raise ValueError("Una fila por toma")
    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        center = 0.30 * d["t"] + 0.27 * j["t"] + 0.43 * u["t"]
        delta = [u["t"] - v["t"] for v in (d, h, g, f, k, j)]
        delta.extend(
            [
                u[v] - k[v]
                for v in (
                    "score",
                    "peak",
                    "mix",
                    "turn",
                    "gap",
                    "remain",
                    "rest",
                    "phase",
                    "maxDef",
                    "post8",
                )
            ]
        )
        delta.extend(
            [
                u["fixedTime"] - center,
                u["fixedEnd"] - u["fixed8"],
                u["fixedEnd"] - u["axialEnd"],
                u["normalEnd"] - u["normalMiddle"],
                u["fixedEnd"] - u["remain"],
                u["spatialEnd"] - u["spatial8"],
                u["lightEnd"] - u["lightChange"],
            ]
        )
        for name in ("noise", "core", "full", "edge"):
            delta.extend(
                [
                    r[:, FIELDS.index(name + "_cross")] - center,
                    r[:, FIELDS.index(name + "_end")] - u["fixedEnd"],
                ]
            )
        x = np.column_stack([*all_fields, *delta, *map(abs, delta), r])
    valid = (
        d["valid"]
        & j["valid"]
        & k["ok"]
        & u["ok"]
        & (r[:, FIELDS.index("valid")] > 0)
        & np.isfinite(x).all(1)
    )
    return x, center, valid


@lru_cache(None)
def parameters():
    data = json.loads(WEIGHTS.read_bytes())
    if (
        data["version"] != 656
        or tuple(data["physical"]) != FIELDS
        or tuple(data["keys"]) != KEYS
        or len(data["trees"]) != 3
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


def compute(f, g, h, d, k, j, u, r):
    x, t, valid = design(f, g, h, d, k, j, u, r)
    trees, (mu, scale, w) = parameters()
    if x.shape[1] != len(mu):
        raise ValueError("Faltan variables")
    score, choice, rival, delta = [np.full(len(t), np.nan) for _ in range(4)]
    use = np.flatnonzero(valid)
    for i in range(0, len(use), 512):
        ix = use[i : i + 512]
        block = x[ix]
        score[ix], rival[ix], delta[ix] = [_walk(block, b) for b in trees]
        choice[ix] = ((block - mu) / scale).clip(-4, 4) @ w
    return {
        "valid": valid,
        "t": t + delta.clip(-0.4, 0.4),
        "score": score,
        "vote": choice,
        "rival": rival,
    }


def load_observations(bank):
    from banco653 import WORK

    with np.load(WORK / f"{bank}_654.npz", allow_pickle=False) as file:
        k = {v: file[v] for v in file if not v.startswith(("control", "paired"))}
    return k, np.column_stack(
        [
            np.load(WORK / f"{bank}_{name}.npy", allow_pickle=False)
            for name in ("fisica", "perfil")
        ]
    )

"""Estimar en una sola exposición la probabilidad relativa de haber recuperado."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from selector630 import _walk

KEYS = (
    "score mixed vote t prior c u",
    "t dt score mixed tail peak remain rest maxDef maxRest at8 slope sigma maxPost worst cos orth closure sensor",
    "score mixed dt t worst remain rest sigma axis",
    "score worst dt t rest remain closure",
    "score worst mix mixMax pair low spread tail peak gap gapU maxGap middle contrast turn phase left mid t minT maxT dt post8 maxPost delay remain rest maxDef maxRest range",
)
WEIGHTS = Path(__file__).with_name("Pesos647.json")


def design(f, g, h, d, k, spatial):
    n = len(d["t"])
    if (
        spatial.shape != (n, 49)
        or np.shape(k["ok"]) != (n,)
        or np.asarray(k["ok"]).dtype.kind != "b"
    ):
        raise ValueError("Dimensión o validez de las observaciones")
    all_fields = [
        source[col]
        for source, names in zip((d, h, g, f, k), KEYS, strict=True)
        for col in names.split()
    ]
    if any(np.shape(v) != (n,) for v in all_fields):
        raise ValueError("Se requiere una fila por observación")
    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        delay = k["t"] - d["t"]
        # La nueva red puede llevar el reloj fuera de la ventana. No
        # limitamos la fecha a ocho segundos para forzar la admisión.
        center = d["t"] + 0.43 * delay.clip(-0.9, 0.9)
        residuals = np.column_stack([src["rest"] for src in (f, g, h, k)])
        deltas = [
            delay,
            k["t"] - h["t"],
            k["t"] - g["t"],
            k["t"] - f["t"],
            k["remain"] - k["rest"],
            k["rest"] - h["rest"],
            k["remain"] - h["remain"],
            k["phase"] - h["at8"],
            k["pair"] - k["score"],
            k["score"] - h["score"],
            k["tail"] - k["turn"],
            k["gap"] - k["middle"],
            k["mix"] - h["mixed"],
        ]
        x = np.column_stack(
            [
                *all_fields,
                *deltas,
                *map(abs, deltas),
                np.std(residuals, axis=1),
                np.max(residuals, axis=1),
                spatial,
            ]
        )
    valid = d["valid"] & k["ok"] & np.isfinite(x).all(axis=1)
    return x, center, valid


@lru_cache(None)
def parameters():
    data = json.loads(WEIGHTS.read_bytes())
    if data["version"] != 647 or tuple(data["keys"]) != KEYS or len(data["trees"]) != 3:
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


def compute(f, g, h, d, k, spatial):
    x, t, valid = design(f, g, h, d, k, spatial)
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
    return dict(
        valid=valid, t=t + delta.clip(-0.4, 0.4), score=score, vote=choice, rival=rival
    )


def load_observations(bank):
    from banco644 import WORK

    with np.load(WORK / f"{bank}_645.npz", allow_pickle=False) as file:
        k = {v: file[v] for v in file if not v.startswith(("control", "paired"))}
    return k, np.load(WORK / f"{bank}_spatial.npy", allow_pickle=False)

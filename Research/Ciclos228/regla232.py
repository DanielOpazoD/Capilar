"""Mantener admisiones del 220, revisar fechas compartidas y separar los rescates."""

import numpy as np
from functools import lru_cache
from rutas228 import ROOT, read
import bosque231 as forest
from senal231 import features, estimate


def safe(a, u):
    return 0.50 * u[:, 1] + 0.50 * a["confidence"]


def guard(a, u):
    # Exigir evidencia nueva y previa. La rama física no ve el pronóstico de las redes.
    return (
        (a["confidence"] > 2.5)
        & (u[:, 0] > 0)
        & (u[:, 1] > 3.0)
        & (u[:, 2] > 0.65)
        & (u[:, 3] > 2.0)
        & (a["odds"] > 2.3)
        & (a["near"] < 0.12)
        & (a["precision"] > 0.48)
        & (a["mass"] > 0.5)
    )


def rescue(a, u, r):
    return (
        guard(a, u)
        & (u[:, 0] > r["raw"])
        & (u[:, 2] > r["quality"])
        & (safe(a, u) > r["safety"])
        & (u[:, 6] >= r["hit"])
        & (u[:, 7] >= r["wide"])
        & (a["spread"] < r["spread"])
        & (u[:, 8] < r["error"])
    )


def date(a, u, r):
    base = np.where(a["h"], a["date"], a["t2"])
    correction = (
        u[:, 5] * r["tree"] + u[:, 4] * r["linear"] + (a["med"] - a["t2"]) * r["mix"]
    )
    new = a["t2"] + np.clip(correction, -0.18, 0.18)
    return np.where(a["c"], base, new).clip(0.25, 9.9)


@lru_cache(maxsize=1)
def policy():
    return (
        read(ROOT / "Modelo231.json"),
        dict(np.load(ROOT / "Bosque231.npz", allow_pickle=False)),
        read(ROOT / "Regla232.json"),
    )


def predict(x, n, old, s, z, t2, checks, clocks, c, h, v):
    m, tree, r = policy()
    a = features(x, n, old, s, z, t2, checks, clocks, m["w"])
    u = np.column_stack([estimate(a, m["model"]), forest.apply(forest.data(a), tree)])
    a.update(c=c, h=h, t2=t2, date=v)
    return c | rescue(a, u, r), date(a, u, r), u

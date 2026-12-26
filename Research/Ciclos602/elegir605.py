"""Elegir una regla por balance en desarrollo y una conservadora, sin análisis de los exámenes."""

import json
from itertools import product

import numpy as np

from datos602 import WORK
from decision605 import cached, decide, signals
from red604 import rows

MIXES = [
    [0, 0, 0, 1],
    [0, 0, 1, 0],
    [0, 0, 1, 1],
    [0, 0, 1, 3],
    [0, 1, 2, 3],
    [1, 1, 2, 4],
]
CUTS = np.arange(0.24, 0.951, 0.01).round(2)


def development(name):
    if name not in ("valida", "ajusta", "piloto"):
        raise ValueError(name)
    meta = rows(name)
    y = np.array([r["verdad"] or 0 for r in meta])
    late = np.array([r["caso"] == "pendiente" for r in meta])
    return cached(name), y, late


def measures(y, l, t, v):
    a = y > 0
    g = ~(a | l)
    err = abs(y - t)
    h = a & (err < 0.5)
    return np.stack(
        [
            v @ j
            for j in (
                h * 1.0,
                a * 1.0,
                g * 1.0,
                l * 1.0,
                np.where(a, err, 0),
                h * (y >= 6) * 1.0,
            )
        ],
        axis=-1,
    )


def grid(data, rule):
    (ref, z, p), y, l = data
    clock, score, valid, _ = signals(ref, z, p, rule)
    ids = np.argsort(np.where(valid, -score, np.inf))
    idx = np.searchsorted(np.where(valid, -score, np.inf)[ids], -CUTS)
    t = clock[ids]
    yy = y[ids]
    ll = l[ids]
    a = yy > 0
    g = ~(a | ll)
    err = abs(yy - t)
    h = a & (err < 0.5)
    q = np.column_stack((h, a, g, ll, np.where(a, err, 0), h & (yy >= 6)))
    return np.vstack([np.zeros(6), q.cumsum(0)])[idx]


def result(data, d):
    _, y, l = data
    return measures(y, l, np.nan_to_num(d), np.isfinite(d))


def choose():
    banks = [development(k) for k in ("ajusta", "valida", "piloto")]
    base = np.array([result(d, d[0][0]["c600"]) for d in banks])
    print("base", base)
    pos = np.array([sum(d[1] > 0) for d in banks])
    best = {}
    all_rules = {}
    for mix, tree, late, scale in product(
        MIXES, [0.0, 0.25, 0.5], [0.0, 0.6, 1.5, 3.0], [0.0, 0.3]
    ):
        start = {"mix": mix, "tree": tree, "late": late, "scale": scale, "amount": 0.8}
        for amount in [0.5, 0.85, 1.1]:
            rule = {**start, "amount": amount}
            matrix = np.array([grid(d, rule) for d in banks])
            h, a, g, l, e, slow = matrix.transpose(2, 0, 1)
            for variant, penalty in [("general", 0.86), ("selectivo", 2.4)]:
                u = (2 * h - a - penalty * g - 4 * l - 0.7 * e + 0.12 * slow) / pos[
                    :, None
                ]
                score = np.average(u, axis=0, weights=[0.6, 0.32, 0.08])
                # Preferir una zona estable y reservar margen ante cambios de distribución.
                smooth = np.convolve(score, np.ones(5) / 5, mode="same")
                smooth[:2] = smooth[-2:] = -np.inf
                mask = (
                    g[:2].sum(0)
                    <= base[:2, 2].sum() * (0.87 if variant == "general" else 0.42)
                ) & (l[:2].sum(0) <= base[:2, 3].sum())
                mask &= (g[2] <= base[2, 2]) & (l[2] <= base[2, 3])
                smooth[~mask] = -np.inf
                j = np.argmax(smooth)
                if smooth[j] > best.get(variant, -np.inf):
                    best[variant] = smooth[j]
                    all_rules[variant] = {**rule, "cut": float(CUTS[j])}
    for variant, rule in all_rules.items():
        print(variant, rule)
        for data in banks:
            print(result(data, decide(*data[0], rule)))
    return all_rules


if __name__ == "__main__":
    (WORK / "Criterio605.json").write_text(json.dumps(choose(), indent=2) + "\n")

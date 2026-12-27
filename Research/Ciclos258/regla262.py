"""Control de evidencia común para las admisiones antiguas y las nuevas."""

import numpy as np
from riesgo261 import proposal
from regla250 import measures


def refute(a, d, q):
    z, p = d["z"], d["prior"]
    # Se evalúa también en los positivos previos. Requiere contradicción por
    # varias fuentes y no solo falta de meseta o una estimación temporal incierta.
    weak = np.maximum(z[:, 3], p[:, 3]) < 0.5
    opposed = np.minimum(z[:, 6], p[:, 6]) > 0.5
    regions = d["regions"]
    no_support = (np.maximum(regions[:, 0], regions[:, 3]) < 0) & (a["rg"][:, 5] <= 0)
    return weak & opposed & (q[:, 0] < 0) & no_support


def gates(a, d, q, margin, soft=0):
    z = d["z"]
    s = measures(a)
    regions = d["regions"]
    return {
        "veto anterior": ~a["veto"],
        "seguimiento insuficiente": a["available"].astype(bool),
        "fuera del especialista lento": (a["late"] > 0.8) & (a["t"] < 8),
        "cruce incierto": (s[:, 0] > 2.5 - soft)
        & (s[:, 1] > 2 - soft)
        & (a["oldlow"] > 0.85 - 0.1 * soft)
        & (q[:, 0] > 1.5 - soft),
        "posible detención": (z[:, 3] > 0.8 - 0.1 * soft)
        & (z[:, 4] > 0.7 - 0.1 * soft)
        & (z[:, 6] < 0.2 + 0.1 * soft),
        "margen G/R insuficiente": (a["rg"][:, 5] > margin - soft),
        "desacuerdo espacial": (np.minimum(regions[:, 0], regions[:, 3]) > -soft),
        "desacuerdo temporal": (q[:, 3] < 0.60 + 0.2 * soft),
    }


def decide(a, d, q, rule, soft=0):
    tests = gates(a, d, q, rule["margin"], soft)
    veto = refute(a, d, q)
    old = a["admitted"]
    gain = ~old & ~veto & np.logical_and.reduce(list(tests.values()))
    ok = (old & ~veto) | gain
    cv = d["cv"]
    # La periferia retiene más peso, con ajuste pequeño de la fecha ya respaldada.
    common = (0.35 * cv[:, 3] + 0.65 * cv[:, 4]).clip(-0.20, 0.20)
    kept = a["t"] + rule["weight"] * common * (a["late"] > 0.80)
    extra = proposal(a, cv, d["z"])
    when = np.where(gain, extra, kept).clip(0.25, 9.9)
    return ok, when, gain, veto, tests

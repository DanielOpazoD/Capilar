"""Puntuación de contraste entre tejido y luz, a partir de una única observación."""

import numpy as np

from decision605 import rules, signals

CUTS = {"607": 0.58, "607S": 0.64}


def score607(ref, z, p, comparison):
    t, score, valid, _ = signals(ref, z, p, rules()["general"])
    return t, score + 0.50 * (comparison - 0.65), valid


def read607(ref, z, p, comparison, mode="607"):
    t, score, valid = score607(ref, z, p, comparison)
    return np.where(valid & (score > CUTS[mode]), t, np.nan)

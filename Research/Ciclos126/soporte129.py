"""Segunda opinión sobre casos ópticamente parecidos, sin hora predicha."""

from puerta127 import score, fit, predict
import numpy as np


def ambiguous(x, f):
    # Evitar que la mayoría de negativos obvios determine cómo discriminar los difíciles.
    part = (f["consensus"] > 0.53) & (f["quality"] > -1.7)
    return np.column_stack(
        [
            x,
            f["quality"].clip(-2.0, 2.0),
            f["consensus"],
            f["minimum"],
            f["disagreement"],
            f["alert"],
        ]
    ), part


def train(x, f, ok, groups):
    h, part = ambiguous(x, f)
    score1 = np.empty(len(x))
    support = []
    for k in np.unique(groups):
        train = part & (groups != k)
        m = fit(h[train], ok[train].astype(float), True)
        score1[groups == k] = predict(h[groups == k], m)
        support.append(m)
    return support, score1


def second(x, f, support):
    return score(ambiguous(x, f)[0], support)

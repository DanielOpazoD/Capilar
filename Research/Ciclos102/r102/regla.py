import numpy as np
from evidencia102 import features, initial, choose, apply_open, aligned


def evidence(a, out):
    u = features(a, out)
    quality = u["quality"] + u["prior"] * 0.65
    risk = u["agreement"] + u["stable"] * 0.4 + u["dist"] * 0.25 + u["risk"]
    vote = 0.65 * u["safe"] + 0.35 * u["support"]
    scores = np.column_stack(
        [
            vote + quality - 1.6 * risk,
            u["vote"] + 0.6 * quality - risk,
            vote + 3 * u["near"] - 2 * risk,
        ]
    )
    dates = u["dates"].copy()
    for j, t in enumerate(dates.T):
        support = aligned(u["curve"], t)
        depth = aligned(u["deficit"], t)
        dates[(support < 0.4) | (depth > 0.14), j] = -1
    ok = (
        (u["tail"] < 0.11)
        & (u["safe"] > 0)
        & (u["gap"] < 0.7)
        & (u["spread"] < 0.5)
        & (u["near"] > 0.35)
        & (u["dist"] < 0.9)
    )
    return scores, dates, ok


def learn(a, before, out, t, shifts, split):
    return choose(evidence(a, out), initial(before, a)[0], t, shifts)


def apply(a, before, out, p):
    return apply_open(a, before, evidence(a, out), p)

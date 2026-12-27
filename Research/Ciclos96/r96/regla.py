import numpy as np
from rescate96 import indicators, initial, choose, decide


def evidence(a, out):
    u = indicators(a, out)
    risk = 8.0 * u["residual"] + 5 * u["variability"] + 6 * u["uncertainty"]
    scores = np.column_stack(
        [
            u["odds"] - risk,
            u["low"] + u["q"] - risk,
            u["odds"] + 0.35 * u["low"] - u["agreement"] - 0.7 * risk,
        ]
    )
    ok = (
        (u["residual"] < 0.135)
        & (u["tail"] < 0.115)
        & (u["ready"] > 0)
        & (u["agreement"] < 0.8)
        & (u["scatter"] < 0.55)
        & (u["width"] < 1.05)
        & (u["low"] > -0.5)
    )
    return scores, u["dates"], ok


def learn(a, before, out, t, shifts, split):
    return choose(evidence(a, out), initial(before, a)[0], t, shifts)


def apply(a, before, out, p):
    return decide(a, before, evidence(a, out), p)

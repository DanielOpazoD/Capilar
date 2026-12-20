import numpy as np
from rescate96 import indicators, initial, choose, decide


def evidence(a, out):
    u = indicators(a, out)
    # Independent of the vote to cross, estimate whether the clock can actually be read.
    closeness = a.v[:, 14].clip(-3, 3)
    reliability = closeness - 1.7 * u["scatter"] - u["width"] - a.v[:, 15]
    base = u["odds"] - 6 * u["residual"] - 4 * u["uncertainty"]
    scores = np.column_stack(
        [
            base + reliability,
            base + 0.35 * u["low"] + 1.45 * reliability,
            u["low"] + u["q"] + reliability,
        ]
    )
    ok = (
        (u["residual"] < 0.13)
        & (u["tail"] < 0.11)
        & (u["ready"] > 0)
        & (u["agreement"] < 0.75)
        & (u["scatter"] < 0.36)
        & (u["width"] < 0.95)
        & (u["low"] > -0.25)
        & (closeness > -0.5)
    )
    return scores, u["dates"], ok


def learn(a, before, out, t, shifts, split):
    return choose(
        evidence(a, out),
        initial(before, a)[0],
        t,
        shifts,
        gaps=(1.0, 0.6, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 100.0),
    )


def apply(a, before, out, p):
    return decide(a, before, evidence(a, out), p)

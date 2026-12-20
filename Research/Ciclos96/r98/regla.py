import numpy as np
from rescate96 import indicators, initial, choose, decide


def evidence(a, out):
    v = indicators(a, out)
    c = out[2]
    scale = np.median(out[4], 1)
    # Disagreement in the last second, relative to initial contrast.
    gap = np.abs(c[:, :3, -4:].mean(1) - c[:, 3:6, -4:].mean(1)).mean((1, 2))
    conflict = gap / (0.05 + np.abs(c[:, :, :3]).mean((1, 2, 3)))
    close = a.v[:, 14].clip(-3, 3)
    penalty = 2 * conflict + 3 * scale + v["scatter"] + v["width"]
    score = v["odds"] - penalty + 0.75 * close
    scores = np.column_stack(
        [
            score,
            score + 0.45 * v["low"] - v["agreement"],
            v["low"] + v["q"] + close - penalty,
        ]
    )
    ok = (
        (v["ready"] > 0)
        & (v["tail"] < 0.12)
        & (v["residual"] < 0.14)
        & (v["low"] > -0.4)
        & (v["agreement"] < 0.9)
        & (v["scatter"] < 0.5)
        & (scale < np.where(v["dates"][:, 0] >= 6, 0.65, 0.50))
        & (conflict < 0.35)
    )
    return scores, v["dates"], ok


def learn(a, before, out, t, shifts, split):
    return choose(
        evidence(a, out),
        initial(before, a)[0],
        t,
        shifts,
        gaps=(0.8, 1.2, 0.45, 1.8, 2.5, 3.0, 4.0, 5.0, 100.0),
    )


def apply(a, before, out, p):
    return decide(a, before, evidence(a, out), p)

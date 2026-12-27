"""Una decisión a 9,9 segundos. Mantener las admisiones de 244 y explicar cada ampliación."""

import numpy as np
from reloj279 import times
from regla250 import allowed, measures


def decide(m, v, shifts, ok274, rule):
    a = m["a"]
    original, extra = times(m, v, shifts)
    t = extra[:, rule["extra"]]
    net = v["net"]
    marker = v["track"][:, -6:].mean(1)
    p = v["prob"][:, -6:].mean(1)
    hold = v["stable"]
    hyp = v["hyp"]
    margin = np.min(hyp[:, [1, 2, 4, 5]], axis=1)
    level = hyp[:, 0]
    shape = hyp[:, 3]
    span = np.maximum(abs(t - v["start"]), abs(t - v["end"]))
    contested = (
        ok274
        & allowed(a, measures(a))
        & (v["risk"][:, 1] < 0.12)
        & (net[:, 4] > 0.90)
        & (margin > 0.5)
        & (v["support"] < 0.085)
        & (a["rg"][:, 5] > 1.5)
    )
    prior = a["from256"]
    tests = {
        "veto anterior": ~a["veto"],
        "seguimiento insuficiente": a["available"].astype(bool),
        "fuera del especialista lento": (a["late"] > 0.80) & (t >= 5.85) & (t < 8.0),
        "sin apoyo previo": prior | (rule["extend"] & contested),
        "sin cambio alrededor del cruce": v["contrast"] > rule["rise"],
        "cruce inestable": (v["end"] - v["start"] < 0.75) & (span < rule["span"]),
        "referencias discordantes": (v["support"] < rule["support"])
        & (v["sensitivity"] < 0.06),
        "cola insuficiente": hold < rule["tail"],
        "detención o cruce tardío": (margin > rule["margin"])
        & (abs(level - shape) < 1.25),
        "respaldo neuronal insuficiente": (net[:, 3] > rule["net"])
        & (p > 0.60)
        & (marker[:, 0] > rule["seen"])
        & (marker[:, 2] < 0.4),
    }
    priorOK = a["admitted"]
    accepted = priorOK | np.logical_and.reduce(list(tests.values()))
    when = np.where(priorOK, original[:, rule["common"]], t)
    scores = np.column_stack(
        [
            m["net"][:, 3],
            net[:, 3],
            marker[:, 0],
            net[:, 4],
            0.10 - hold,
            margin,
            v["start"],
            v["end"],
            v["optical"],
            v["color"][:, -6:].mean(1),
            v["support"],
            v["mean"][:, -6:].mean(1),
            v["sigma"][:, -6:].mean(1),
            v["risk"],
            a["t"],
            net[:, 1],
            level,
            t,
            shape,
            v["contrast"],
            v["sensitivity"],
            marker[:, 2],
            p,
        ]
    )
    if scores.shape != (len(t), 25) or not all(
        np.isfinite(z).all()
        for z in [scores, when, shifts, hyp, net, v["track"], v["combined"]]
    ):
        raise ValueError("Evidencia incompleta")
    return accepted, when, tests, scores

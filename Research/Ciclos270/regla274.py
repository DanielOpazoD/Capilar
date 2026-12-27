"""Una decisión a 9,9 s. Conservar la admisión de 244 y exigir evidencia para cada alta."""

import numpy as np
from regla250 import allowed, measures
from reloj274 import dates


def decide(
    a,
    d,
    q,
    z,
    dt,
    priorScores,
    ok268,
    time268,
    opt,
    alt,
    net,
    mean,
    sigma,
    prob,
    risk,
    shift,
    rule,
):
    previous, additional = dates(a, d, z, dt, net, shift)
    base = a["t"]
    old = a["admitted"]
    t = additional[:, rule["extra"]]
    score = measures(a)
    supported = (
        allowed(a, score)
        & (score[:, 0] > 2.7)
        & (score[:, 1] > 2.2)
        & (a["low"] > 0.65)
    )
    standard = a["from256"]
    # La concordancia entre redes no basta si son vulnerables al mismo desplazamiento.
    tail = prob[:, -6:].mean(1)
    level = mean[:, -6:].mean(1)
    spread = sigma[:, -6:].mean(1)
    observability = (
        0.55 * net[:, 4]
        + 0.45 * tail
        - 0.20 * risk[:, 0]
        - 0.35 * risk[:, 1]
        - 0.15 * risk[:, 2]
    )
    severe = ~standard
    tests = {
        "veto anterior": ~a["veto"],
        "seguimiento insuficiente": a["available"].astype(bool),
        "fuera del especialista lento": (a["late"] > 0.8) & (t >= 6) & (t < 8),
        "sin apoyo previo": standard | supported,
        "contraste regional insuficiente": standard
        | (a["rg"][:, 5] > rule["contrast"]),
        "detención compatible": (alt[:, 4] > rule["margin"]) & (alt[:, 6] < 0.35),
        "sensibilidad óptica": (opt[:, 2] < rule["cap"] + 0.01 * standard)
        & (level < 0.10),
        "incertidumbre compartida": (observability > rule["minimum"] - 0.12 * standard)
        & (net[:, 3] > 0.70)
        & (net[:, 6] < 0.30),
        "relojes discordantes": (abs(t - net[:, 1]) < 0.6)
        & (abs(t - (base + dt)) < 0.40),
        "falta confirmación tardía": ~severe
        | ((priorScores[:, 2] > rule["support"]) & (z[:, 4] > 0.75)),
    }
    additional_ok = np.logical_and.reduce(list(tests.values()))
    when = np.where(
        old, np.where(a["late"] > 0.8, previous[:, rule["common"]], base), t
    )
    scores = np.column_stack(
        [
            z[:, 3],
            net[:, 3],
            tail,
            net[:, 4],
            alt[:, 0],
            alt[:, 4],
            alt[:, 6],
            alt[:, 1],
            alt[:, 2],
            opt[:, :2].mean(1),
            opt[:, 2],
            level,
            spread,
            risk,
            base,
            net[:, 1],
            base + dt,
            t,
            observability,
        ]
    )
    if not all(
        np.isfinite(b).all()
        for b in [when, scores, priorScores, opt, alt, mean, prob, sigma, net, shift]
    ):
        raise ValueError("Evidencia no finita")
    return old | additional_ok, when, tests, scores

"""Decisión 250. La estabilización es evidencia adicional y no define el T90."""

import numpy as np
from coherencia249 import nested


def measures(a):
    o = a["optical"]
    z = a["cv"]
    tree = a["tree"]
    p = nested(z)
    q = a["rg"]
    risk = np.minimum(a["prior"], 0.5 * (z[:, 0] + z[:, 4]))
    level = np.minimum(a["oldrisk"], np.minimum(z[:, 0], z[:, 4]))
    # Se descuenta el desacuerdo óptico sin asumir que los testigos son independientes.
    light = (
        0.35 * np.tanh(o[:, 5])
        + 0.20 * np.tanh(q[:, 5])
        + 0.20 * o[:, 6]
        + 0.15 * np.tanh(a["green"] / 0.025)
        - 0.30 * a["sensitive"]
    )
    score = (
        0.40 * z[:, 3]
        + 0.20 * a["hit238"]
        + 0.20 * (a["trust"] - 0.5) * 4
        + 0.20 * (tree[:, 1] - 0.5) * 4
    )
    return np.column_stack([risk, level, light, score, p[:, 2], p[:, 1]])


def allowed(a, stats, soft=0.0):
    p = a["optical"]
    return (
        ~a["veto"]
        & ~a["admitted"]
        & a["available"]
        & (a["t"] < 8)
        & (p[:, 0] > 6 - soft * 3)
        & (p[:, 7] > 0.8 - soft * 0.1)
        & (p[:, 8] > 0.1 - soft * 0.05)
        & (p[:, 5] > -1.5 - soft)
        & (a["width"] < 0.85 + soft * 0.3)
        & (abs(a["post"][:, 1] - a["t"]) < 0.40 + soft * 0.2)
        & (a["oldlow"] > 0.88 - soft * 0.1)
        & (a["stop"] < 0.16 + soft * 0.1)
        & (a["low"] > 0.55 - soft * 0.1)
        & (stats[:, 4] < 0.065 + soft * 0.04)
    )


def quality(a, stats, rule, soft=0.0):
    r, h, m, e, w = rule
    if m >= 1:
        # Especialista lento. Sin metadatos de duración. Requiere evidencia posterior
        # a los cinco segundos y margen tardío positivo frente a la falange.
        return (
            (stats[:, 0] > r - soft)
            & (stats[:, 1] > r - 0.5 - soft)
            & (a["late"] > 0.80 - soft * 0.2)
            & (a["rg"][:, 5] > m - soft)
            & (a["optical"][:, 6] >= 0.50 - soft * 0.5)
            & (a["tree"][:, 3] < e + soft * 0.06)
            & (a["width"] < w + soft * 0.2)
            & (stats[:, 3] > h - soft * 0.4)
        )
    return (
        (stats[:, 0] > r - soft)
        & (stats[:, 1] > r - 0.50 - soft)
        & (stats[:, 2] > m - soft * 0.45)
        & (stats[:, 3] > h - soft * 0.45)
        & (a["tree"][:, 3] < e + soft * 0.06)
        & (a["width"] < w + soft * 0.2)
    )


def times(a):
    t = a["t"]
    forest = a["tree"][:, 0]
    prior = a["shift238"]
    post = a["post"][:, 2] - t
    consensus = np.where(prior * forest > 0, 0.5 * (prior + forest), 0)
    # La entrada anterior ya incorpora un cambio de tiempo para algunos casos.
    old = np.column_stack(
        [
            np.zeros(len(t)),
            prior.clip(-0.09, 0.09),
            forest.clip(-0.09, 0.09),
            consensus.clip(-0.09, 0.09),
        ]
    )
    extra = np.column_stack(
        [
            np.zeros(len(t)),
            prior,
            forest,
            0.5 * (prior + forest),
            0.5 * (prior + forest) + 0.25 * post,
            0.5 * (a["cv"][:, 5] + forest),
        ]
    ).clip(-0.28, 0.28)
    return old, extra


def decide(a, rule):
    stats = measures(a)
    ok = allowed(a, stats) & quality(a, stats, rule["thresholds"])
    old, add = times(a)
    admit = a["admitted"] | ok
    dt = np.where(ok, add[:, rule["extra"]], old[:, rule["clock"]] * rule["weight"])
    return admit, (a["t"] + dt).clip(0.25, 9.9), ok, stats

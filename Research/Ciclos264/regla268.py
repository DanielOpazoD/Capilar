"""Proteger la lectura previa y exigir evidencia tardía para ampliarla."""

import numpy as np
from regla262 import gates, refute
from riesgo261 import proposal


def decide(a, d, q, z, check, c, dt, rule):
    # La familia general del ensayo 265 sirve de control interno.
    verifier = check[:, 1:, 0]
    pulse = verifier.mean(1)
    weakest = verifier.min(1)
    base = a["t"]
    learned = base + dt
    dated = proposal(a, d["cv"], d["z"])
    combined = (2 * learned + dated) / 3
    if not all(np.isfinite(x).all() for x in (base, z, check, c, dt, q, combined)):
        raise ValueError("Evidencia no finita")
    # El umbral de margen es una medida de señal y ruido, no una probabilidad.
    checks = gates(a, d, q, rule["margin"])
    corroborated = np.logical_and.reduce(list(checks.values()))
    strong = a["from256"] | corroborated
    tests = {
        "veto anterior": ~a["veto"] & ~refute(a, d, q),
        "seguimiento insuficiente": a["available"].astype(bool),
        "fuera del especialista lento": (a["late"] > 0.8)
        & (combined >= 6)
        & (combined < 8),
        "sin apoyo previo": strong,
        "detención en la cola": (pulse > rule["late"]) & (weakest > rule["floor"]),
        "desacuerdo neuronal": (z[:, 3] > rule["net"]) & (z[:, 6] < rule["stop"]),
        "color residual dudoso": (c[:, 1] > 0) & (c[:, 2] + c[:, 5] < rule["residual"]),
        "relojes discordantes": (abs(learned - dated) < 0.30)
        & (abs(combined - z[:, 1]) < rule["gap"]),
        "sin doble confirmación": a["from256"]
        | ((pulse > rule["single"]) & (z[:, 4] > 0.75)),
    }
    old = a["admitted"]
    add = ~old & np.logical_and.reduce(list(tests.values()))
    # Conservar los tiempos previos o la pequeña corrección de 262, según calibración.
    baseline = base + rule["common"] * (a["proposed"] - base)
    when = np.where(old, baseline, combined).clip(0.25, 9.9)
    scores = np.column_stack(
        [
            d["z"][:, 3],
            z[:, 3],
            pulse,
            z[:, 4],
            c[:, 0],
            c[:, 1],
            c[:, 2],
            c[:, 5],
            a["rg"][:, 5],
            base,
            z[:, 1],
            learned,
            dated,
            z[:, 6],
            weakest,
        ]
    )
    return old | add, when, tests, scores

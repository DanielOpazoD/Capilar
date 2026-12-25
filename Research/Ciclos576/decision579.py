"""Decisión por señal. Separar el tiempo estimado de la ventana necesaria para confirmarlo."""

import numpy as np


def decide(p, q, aux=False):
    # Dos representaciones del mismo video. La coincidencia no equivale a independencia.
    d = p[:, :, 8].mean(1)
    deviation = p[:, :, 8].std(1)
    support = np.sqrt(p[:, :, 0] * p[:, :, 10])
    strength = support.mean(1) - 0.25 * deviation - 0.15 * support.std(1)
    gap = abs(q["d"] - d)
    evidence = strength + 0.20 * (q["score"] - 0.50) - 0.06 * gap
    # A los 8 s la red fecha mejor. Con la cola el reloj físico gana peso.
    ratio = 0.65 if aux else 0.85
    estimate = ratio * d + (1 - ratio) * q["d"]
    stable = (
        (q["significance"] > 15)
        & (q["stability"] < 0.29)
        & (q["wander"] < 0.60)
        & (q["score"] > 0.50)
    )
    limit = np.where(stable, 0.88 if aux else 0.91, 0.94)
    checks = [
        ("señal o giro incompletos", q["valid"] & np.isfinite(p).all((1, 2))),
        ("contraste o textura insuficiente", (q["amp"] > 0.27) & (q["tex"] > 0.001)),
        ("ruido del reposo", q["noise"] < 0.055),
        ("sin acuerdo dentro de 8 s", (d > 0) & (d < 8) & (q["d"] > 0) & (q["d"] < 8)),
        ("no descarta detención", (q["tail"] > 6) & (q["below"] < 0.099)),
        ("relojes discordantes", (gap < 0.38) & (deviation < 0.17)),
        ("gradiente inestable", (q["significance"] > 10) & (q["stability"] < 0.34)),
        ("respaldo físico débil", q["score"] > 0.38),
        ("alternativas plausibles", evidence > limit),
    ]
    reason = np.select(
        [~v for k, v in checks], [k for k, v in checks], default="candidata"
    )
    failures = np.array(
        [" | ".join(k for k, v in checks if not v[j]) for j in range(len(d))]
    )
    usable = reason == "candidata"
    neural = np.where(q["valid"] & (strength > 0.80) & (d > 0) & (d < 8), d, np.nan)
    return {
        "time": np.where(usable, estimate, np.nan),
        "reason": reason,
        "failures": failures,
        "neural": neural,
        "d": d,
        "rank": evidence,
        "level": limit,
        "sd": deviation,
    }


def combine(first, second, prefix_matches):
    # La segunda lectura solo puede añadir cifras. No revocar ni volver a fechar la primera.
    new = np.asarray(prefix_matches) & np.isfinite(second["time"])
    when = np.where(np.isfinite(first["time"]), 8, np.where(new, 10, 0))
    time = np.where(when == 8, first["time"], np.where(new, second["time"], np.nan))
    return time, when

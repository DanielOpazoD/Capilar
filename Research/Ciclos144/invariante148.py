"""Hipótesis secundaria. Proyección del componente lineal de luz común."""

import numpy as np
from inferir146 import infer
from referencias144 import optics, merge


def remove(x):
    # Estimar pendiente lineal con intercepto libre sobre las dos referencias.
    # Se aplica sólo a la comprobación retrospectiva una vez vista la cola.
    u = np.linspace(-0.5, 0.5, x.shape[1], dtype=np.float64)
    avg = 0.5 * (x[:, :, 178:181].astype(float) + x[:, :, 185:188].astype(float))
    slope = (avg * u[None, :, None]).sum(1) / (u @ u)
    delta = (u + 0.5)[None, :, None] * slope[:, None]
    corrected = x.copy()
    for start in [178, 185, *range(192, 244, 4)]:
        corrected[:, :, start : start + 3] -= delta
    return corrected


def review(x):
    normalized = remove(x)
    z = infer(normalized, False, False)
    d, s, w = merge(z, optics(normalized))
    return dict(
        residue=d[:, -3:].max(1),
        risk=s[:, -3:].mean(1),
        corroboration=(z["stable"][:, :3, -2:].mean(2) > 0).sum(1),
        confidence=(w * z["stable"]).sum(1)[:, -2:].mean(1),
        low=(w * z["vote"]).sum(1)[:, -3:].min(1),
    )


def supplement(accepted, obs, margin, previous, review):
    # No modificar las decisiones históricas. Para recuperar una abstención
    # se exige persistencia óptica y corroboración del detector 136.
    risk = review["risk"] + 0.012 * np.maximum(-margin, 0)
    extra = ~accepted & obs["persistent"] & previous & (risk < 0.031)
    return accepted | extra, risk


def read_one(path):
    from lector148 import (
        Reader,
        registered,
        optical,
        screen,
        review as legacy,
        finish,
        infer140,
        message,
    )

    reader = Reader()
    raw, start = registered(path)
    if raw is None:
        return "Sin seguimiento"
    x = optical(raw[None])
    x[:, :, :172] = 0
    a, m, f, o = screen(x, reader.policy)
    if not f["persistent"][0]:
        return "Sin confirmación óptica"
    corrected = review(x)
    if not a[0] and corrected["risk"][0] + 0.012 * max(-m[0], 0) >= 0.031:
        return "Incertidumbre excesiva"
    t, old, again = legacy(path)
    if not np.array_equal(raw, again) or abs(start - t[0]) > 1e-6:
        return "Sin seguimiento reproducible"
    b, _ = supplement(a, f, m, old["previous"], corrected)
    if not b[0]:
        return "Falta corroboración"
    events, _ = finish(
        b,
        t,
        old,
        infer140(x, True, False),
        infer(x, True, False),
        o,
        reader.policy["clock"],
    )
    return message(events[0])


if __name__ == "__main__":
    import sys
    from pathlib import Path

    for path in sys.argv[1:]:
        print(read_one(Path(path)))

"""Control cromático de la película. La falange y el pulpejo cumplen funciones distintas."""

import numpy as np


def signal(values):
    x = np.asarray(values, dtype=float)
    if x.shape != (38, 13, 24) or not np.isfinite(x).all():
        raise ValueError("Se necesitan las 38 ventanas y 13 zonas")
    pulp = x[..., :3]
    shaft = x[..., 6:9]
    rel = pulp - shaft
    start = rel[:6].mean((0, 1))

    def end(v):
        return v[-5:].mean((0, 1))

    def chrom(d):
        r, g, b = end(d)
        return float(g - 0.5 * (r + b))

    r, g, b = end(rel)
    # Si cambia la cantidad del mismo color, la dirección entre azul-rojo y verde-rojo
    # debería permanecer aproximadamente estable incluso al acercarse al reposo.
    ratio = (start[2] - start[0]) / max(3.0, start[1] - start[0])
    return dict(
        pulp=chrom(pulp),
        shaft=chrom(shaft),
        relative=chrom(rel),
        mismatch=float((b - r) - ratio * (g - r)),
        blue=float((b - r) / max(3.0, start[2] - start[0])),
    )


def coherent(a):
    return (
        min(a["pulp"], a["relative"]) >= -0.50
        and a["shaft"] >= -1.0
        and abs(a["mismatch"]) <= 1.0
        and abs(a["blue"]) <= 0.10
    )

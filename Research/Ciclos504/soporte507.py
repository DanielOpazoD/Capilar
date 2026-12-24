"""Veto por regiones ausentes en las ventanas de confirmación."""

import numpy as np


def support(x):
    if x.shape != (19, 372) or not np.isfinite(x).all():
        raise ValueError("Matriz incompatible")
    # Una transición ausencia-presencia puede alterar la dispersión y derivada.
    # Exigir presencia de las 25 celdas y cuatro referencias desde 4,5 s.
    present = x[:, 251:364:4] > 0.5
    complete = present.all(axis=1)
    return dict(
        complete=bool(complete[8:].all()),
        first=int(complete.argmax()) if complete.any() else None,
        minimum=int(present[8:].sum(1).min()),
    )

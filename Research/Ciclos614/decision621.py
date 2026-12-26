"""Confirmar el reposo por dos reconstrucciones y por contraste observado."""

import numpy as np


def near_rest(old, new):
    # Margen de desacuerdo interno. Las unidades son fracción del eje inicial.
    # No es un límite estadístico de cobertura ni una medición de perfusión.
    extent = np.maximum.reduce(
        (
            np.abs(1 - old["late"]),
            np.abs(1 - old["residual"]),
            np.abs(new["residual"]) + 2 * new["uncertainty"],
            np.abs(new["prior"]),
        )
    )
    return extent < 0.01


def restrict(base, candidate, old, new, mode="621"):
    """Solo añade condiciones a los rescates. No puede despertar un rechazo de 620."""
    if mode not in ("621", "621S"):
        raise ValueError("Versión de confirmación desconocida")
    allow = np.isfinite(base)
    if mode == "621":
        allow |= near_rest(old, new)
    return np.where(allow, candidate, np.nan)

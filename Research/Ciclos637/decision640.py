"""Fechar y comprobar una cifra previa sin abrir admisiones nuevas."""

import numpy as np


def quality(clock, h, d):
    valid = d["valid"] & np.isfinite(clock)
    for key in ("t", "score", "mixed", "vote", "c", "u"):
        valid &= np.isfinite(d[key])
    return valid & h["ok"]


def check(previous, valid, h, d):
    before = np.isfinite(previous)
    plausible = valid & (d["t"] > 0) & (d["t"] <= 8)
    # Un cruce proyectado fuera de ventana no se traslada al límite.
    shift = np.clip(d["t"] - previous, -0.5, 0.5)
    adjusted = np.where(plausible & before, previous + 0.55 * shift, previous)
    # Revisar un posible déficit enmascarado por otro cambio de luz.
    # El reloj extendido por sí solo perjudica a algunas llegadas reales.
    partial = (d["mixed"] > 1) & (h["peak"] > 0.6)
    late = (h["t"] > 8) & (h["post8"] > 0.5) & (d["score"] < 0)
    doubtful = (d["score"] < -1.2) & (h["score"] < 0)
    veto = valid & before & (partial | late | doubtful)
    return adjusted, np.where(veto, np.nan, adjusted)

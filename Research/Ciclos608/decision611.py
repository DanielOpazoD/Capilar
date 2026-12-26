"""Reloj combinado y evaluación de soporte a partir de una sola señal."""

import json
from functools import lru_cache

import numpy as np

from reconstruir610 import HERE


def table(t, score, f):
    """Los índices de las distintas redes no identifican el simulador."""
    limit = np.maximum(t - 7.0, 0)
    dt = f["time"] - t
    dp = f["path"] - t
    dc = f["color"] - t
    # Acotar la influencia de extrapolaciones incompatibles.
    clocks = np.column_stack([dt, dp, dc])
    distance = np.abs(clocks)
    d = clocks.clip(-0.45, 0.45)
    max_error = distance.max(1)
    evidence = np.column_stack(
        [
            t,
            limit,
            score,
            f["score"],
            f["minscore"],
            f["spread"],
            f["presence"],
            f["mixed"],
            f["sd"],
            distance.clip(max=2.0),
            abs(f["path"] - f["color"]).clip(max=2.0),
            f["late"],
            f["amplitude"],
            f["residual"],
            f["uncertainty"],
            np.minimum(score, 0.58),
            f["score"] * score,
            f["late"] - f["residual"],
        ]
    )
    # El error del reloj de 607 cambia según la incertidumbre de fase y el tiempo.
    weight = np.column_stack(
        [np.ones(len(t)), t / 8, limit, f["sd"].clip(max=0.5), max_error.clip(max=1)]
    )
    reg = np.column_stack(
        [weight, (d[:, :, None] * weight[:, None]).reshape(len(t), -1)]
    )
    return np.nan_to_num(evidence), np.nan_to_num(reg)


@lru_cache(None)
def parameters():
    return json.loads((HERE / "Ajuste611.json").read_text())


def correction(t, s, f, w=None):
    if w is None:
        w = parameters()
    x, r = table(t, s, f)
    score = (x - w["center"]) / w["scale"] @ w["classifier"] + w["intercept"]
    delta = (r @ w["regression"]).clip(-0.35, 0.35)
    return t + delta, score


def decide(t, s, valid, f, mode="612"):
    """t y s proceden de 607 antes de abstenerse. No se permite cambiar el soporte."""
    if mode not in {"612", "612R", "611B", "611S", "611T"}:
        raise ValueError("Lector desconocido")
    tc, rank = correction(t, s, f)
    # Se mantiene el umbral de 607. 611T solo revisa el reloj.
    previous = s > 0.58
    support = valid & (t > 0) & (t <= 8) & (tc > 0) & (tc <= 8)
    if mode == "611T":
        return np.where(support & previous, tc, np.nan)
    # Veto por evidencia conjunta en contra o por compensación óptica marcada.
    veto = (rank < -0.85) | ((f["mixed"] > 1.25) & (f["mixed"] - f["score"] > 7.0))
    keep = previous & ~veto
    if mode != "611S":
        # Mayor cobertura en el brazo exploratorio, separado del criterio primario.
        threshold, minimum = (4.5, 0.8) if mode == "611B" else (7.25, 1.25)
        consistent = (
            (np.abs(f["color"] - f["time"]) < 0.45)
            & (np.abs(f["color"] - f["path"]) < 0.4)
            & (f["time"] < 7.8)
            & (f["amplitude"] > 0.18)
        )
        if mode == "612R":
            # Confirmación retrospectiva de rescates nuevos. El reloj sigue en T90.
            # Ambas salidas comparten red. No equivalen a dos sensores independientes.
            consistent &= (np.abs(1 - f["late"]) < 0.02) & (
                np.abs(1 - f["residual"]) < 0.02
            )
        keep |= ~previous & consistent & (rank > minimum) & (f["score"] > threshold)
    return np.where(keep & support, tc, np.nan)

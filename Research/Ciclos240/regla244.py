"""Separar admisión y tiempo. Conservar siempre la abstención si hubo veto del acuerdo anterior."""

import numpy as np


def scores(f, q, z):
    # Tres condiciones diferentes. El menor margen impide compensar un veto con muchos votos correlacionados.
    calibrated = np.minimum(q[:, 0], q[:, 1])
    confidence = np.minimum(f["prior"], 0.5 * (z[:, 3] + z[:, 4]))
    risk = np.minimum(calibrated, confidence)
    # La meseta exige evidencia de recuperación más allá del 90 %. La sensibilidad aprendida
    # y la variación al cambiar de referencia descuentan evidencia, sin forzar un cruce por color.
    optical = (
        0.12 * np.tanh(f["lower"] / 0.025)
        + 0.06 * (f["vote"] - 2)
        + 0.10 * (f["agree"] - 0.5)
    )
    plateau = q[:, 2] + optical - 0.75 * f["sensitive"]
    quality = (
        0.50 * q[:, 3]
        + 0.25 * z[:, 5]
        + 0.25 * (np.log(f["hit"].clip(0.01, 0.99) / (1 - f["hit"]).clip(0.01, 0.99)))
    )
    return np.column_stack([risk, plateau, quality])


def admit(f, stats, z, thresholds, soft=0.0):
    gates = (stats > np.asarray(thresholds) - soft).all(1)
    # Comprobaciones de seguridad independientes de la cuadrícula de calibración.
    return (
        gates
        & f["available"]
        & (f["near"] < 0.15 + soft * 0.10)
        & (f["tail"] < 0.14 + soft * 0.04)
        & (f["low"] > 0.45 - soft * 0.2)
        & (f["ready"] > 0.15 - soft * 0.1)
        & (abs(f["med"] - f["base"]) < 0.28 + soft * 0.2)
        & (z[:, 9] > 0.9 - soft * 0.05)
        & (z[:, 10] < 0.34 + soft * 0.1)
        & (f["base"] < 8.0)
        & (f["width"] < 0.55 + soft * 0.3)
    )


def combine(f, q, prior, rule):
    z = prior["tests"]
    s = scores(f, q, z)
    # Prohibido reabrir un caso que admitía 232 y que el acuerdo retiró.
    add = admit(f, s, z, rule["thresholds"]) & ~prior["choose"] & ~prior["admitted"]
    take = prior["choose"] | add
    # Corrección pequeña solo si el bosque anterior y la regresión de 243 comparten dirección.
    # La rama sin corrección se mantiene como comparación.
    shift = np.where(z[:, 7] * q[:, 6] > 0, 0.5 * (z[:, 7] + q[:, 6]), 0.0).clip(
        -0.08, 0.08
    )
    kept = prior["clock"]
    when = np.where(
        add,
        f["base"] + rule["rescue"] * (f["med"] - f["base"]).clip(-0.18, 0.18),
        kept + rule["shift"] * shift * f["available"],
    )
    return take, when.clip(0.25, 9.9), s, add

"""Aprender correcciones pequeñas de fecha con residuos robustos y desacuerdos de relojes."""

import numpy as np


def basis(a, s, clocks, t2):
    w = a["oldtime"]
    j = (clocks - w[:, None]).clip(-0.6, 0.6)
    vote = (a["when"] - w).clip(-0.6, 0.6)
    z = np.column_stack(
        [j, vote, t2 - w, w, s[:, 1:], np.ptp(j, 1), abs(vote), a["precision"]]
    )
    # Transición gradual entre duraciones, calculada solo con la propuesta.
    gate = np.tanh((w - 4.5) / 1.5)
    return np.column_stack([z, gate, gate[:, None] * z[:, :6]])


def learn(x, t, w, mask):
    y = (t - w)[mask].clip(-0.8, 0.8)
    center = x[mask].mean(0)
    scale = x[mask].std(0).clip(0.01)
    z = ((x[mask] - center) / scale).clip(-3.0, 3.0)
    beta = np.zeros(z.shape[1])
    for _ in range(12):
        weight = 0.12 / np.maximum(0.12, abs(y - z @ beta))
        beta = np.linalg.solve(
            (z.T * weight) @ z + 160 * np.eye(z.shape[1]), (z.T * weight) @ y
        )
    return dict(center=center.tolist(), scale=scale.tolist(), beta=beta.tolist())


def shift(x, p):
    return (((x - p["center"]) / p["scale"]).clip(-3, 3) @ p["beta"]).clip(-0.18, 0.18)

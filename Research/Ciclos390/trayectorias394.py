"""Comparar explicaciones de una misma estimación del déficit. Solo NumPy."""

from functools import lru_cache

import numpy as np

T = np.arange(38) * 0.25 + 0.5
FAMILIES = ("Hill suave", "Hill rápida", "exponencial", "doble gradual", "doble rápida")
FLOORS = np.array([0.0, 0.101, 0.110, 0.120])
DRIFT = np.array([-0.015, 0.0, 0.015])


def mixture(u, w):
    # Anclar exactamente en 0,10 bajo la hipótesis de que el proceso continúa.
    a, b = 0.0, 10.0
    for _ in range(50):
        c = (a + b) / 2
        if w * np.exp(-3 * c) + (1 - w) * np.exp(-0.72 * c) > 0.1:
            a = c
        else:
            b = c
    return w * np.exp(-3 * c * u) + (1 - w) * np.exp(-0.72 * c * u)


@lru_cache(maxsize=1)
def templates():
    # Dimensiones: cinética, tiempo hipotético, detención, deriva y observación.
    u = T[None, :] / T[:, None]
    curves = np.array(
        [
            1 / (1 + 9 * u**1.6),
            1 / (1 + 9 * u**3.2),
            10 ** (-u),
            mixture(u, 0.37),
            mixture(u, 0.68),
        ]
    )
    floor = np.maximum(curves[:, :, None, :], FLOORS[None, None, :, None])
    visible = floor[:, :, :, None, :] + DRIFT[:, None] * (T / 10)
    # Las ventanas están correlacionadas. Dar el peso total de unas seis observaciones.
    precision = (6 / len(T)) / (0.021 + 0.10 * curves.mean((0, 1))) ** 2
    library = visible.reshape(-1, len(T))
    return curves, floor, library, precision


def reconstruct(deficit, density):
    """Devuelve pesos relativos del ajuste, sin asumir independencia de la red."""
    d = np.asarray(deficit, dtype=float)
    q = np.asarray(density, dtype=float)
    if (
        d.ndim != 2
        or d.shape[1:] != (38,)
        or q.shape != d.shape
        or not np.isfinite(d).all()
        or not np.isfinite(q).all()
        or np.any(q < 0)
        or not np.allclose(q.sum(1), 1, atol=1e-5)
    ):
        raise ValueError("Perfil o masa inválida")
    curves, floors, library, w = templates()
    # Omitir la constante cuadrática común a todas las hipótesis de una película.
    score = (d * w) @ library.T - 0.5 * (library**2 @ w)
    score = score.reshape(len(d), len(curves), len(T), len(FLOORS), len(DRIFT))
    score -= score.max((1, 2, 3, 4), keepdims=True)
    p = np.exp(score) * np.array([0.2, 0.6, 0.2])
    p = p.sum(4) * np.array([0.5, 1 / 6, 1 / 6, 1 / 6])
    p /= p.sum((1, 2, 3), keepdims=True)
    yes = p[:, :, :, 0]
    cross = yes.sum((1, 2))
    clock = yes.sum(1) / cross[:, None]
    # Combinación geométrica templada. La misma red origina ambas distribuciones.
    pooled = (q + 1e-12) ** 0.64 * (clock + 1e-12) ** 0.36
    pooled /= pooled.sum(1, keepdims=True)
    fit = (yes.reshape(len(d), -1) @ curves.reshape(-1, 38)) / cross[:, None]
    stop = p[:, :, :, 1:].reshape(len(d), -1) @ floors[:, :, 1:].reshape(-1, 38)
    stop /= np.maximum(1e-120, p[:, :, :, 1:].sum((1, 2, 3)))[:, None]
    result = []
    for i, a in enumerate(pooled):
        cdf = a.cumsum()
        low, median, high = np.interp([0.1, 0.5, 0.9], cdf, T + 0.125)
        weights = p[i].sum((1, 2))
        result.append(
            {
                "fit": fit[i].tolist(),
                "stalled": stop[i].tolist(),
                "cross": float(cross[i]),
                "time": float(median),
                "before": float(np.interp(0.5 * cdf[29], cdf[:30], T[:30] + 0.125)),
                "p8": float(a[30:].sum()),
                "low": float(low),
                "high": float(high),
                "family": FAMILIES[weights.argmax()],
                "mix": weights.tolist(),
                "physical": float(np.interp(0.5, clock[i].cumsum(), T + 0.125)),
                "density": a.tolist(),
            }
        )
    return result

"""Desafío externo. Onda por las 13 regiones materiales del simulador, antes de la cámara."""

import numpy as np
from functools import wraps


def wave(level, direction, weights):
    # Promedio exacto, [0,1], derivada respecto del nivel entre 0,20 y 1,80.
    u = direction - direction @ weights
    u = u / max(np.max(abs(u)), 1e-12)
    y = level[:, None]
    return y + 0.80 * u * y * (1 - y)


def pattern(seed):
    return ("centro", "borde", "izquierda", "derecha")[(seed - 31094001) % 4]


def coupled(original):
    @wraps(original)
    def curve(h, r, t):
        a, ix, w, d, goal = original(h, r, t)
        if r["family"] == "nula":
            return a, ix, w, d, goal
        s = r["hand"]
        weights = np.bincount(ix, weights=w, minlength=13)
        yy, xx = np.unravel_index(h.layers[h.target][0], h.owner.shape)
        dist = np.hypot(xx - xx @ w, yy - yy @ w)
        orientation = pattern(s)
        q = {
            "centro": -dist,
            "borde": dist,
            "izquierda": -xx.astype(float),
            "derecha": xx,
        }[orientation]
        direction = np.bincount(ix, weights=w * q, minlength=13) / np.maximum(
            weights, 1e-12
        )
        direction[weights < 1e-9] = direction @ weights
        # Dos finales simétricos a ambos lados del corte. Mismos fotogramas hasta divergencia.
        cap = 1 - r["ceiling"] if r["ceiling"] else 0.905 + 0.005 * ((s // 4) % 2)
        level = np.clip(1 - d, 0, cap)
        local = wave(level, direction, weights)
        assert np.allclose(local @ weights, level, atol=1e-9)
        assert (
            np.diff(local, axis=0).min() > -1e-8
            and local.min() >= -1e-8
            and local.max() <= 1 + 1e-8
        )
        return 1 - local, ix, w, 1 - level, goal

    return curve

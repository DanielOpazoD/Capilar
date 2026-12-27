"""Corrección acotada sobre las cifras existentes. Sin deserializar objetos de Python."""

import numpy as np

from reloj673 import apply, features


def inputs(old, pred):
    x = features(old, pred, "mapas")
    a, b = pred[:, 0, 0], pred[:, 1, 0]
    p, q = pred[:, 0, 1], pred[:, 1, 1]
    return np.column_stack(
        [
            x,
            a,
            b,
            a - b,
            p - q,
            np.abs(a - b),
            np.abs(a - old),
            np.abs(b - old),
            np.minimum(p, q),
            pred[:, 2, :],
        ]
    ).astype("f")


def forest(x, params):
    # Todos los árboles tienen la misma profundidad máxima, pero distinto número de nodos.
    left, right, index, cut, value = (
        params[k] for k in ("left", "right", "index", "cut", "value")
    )
    trees = np.arange(len(left))
    nodes = np.zeros((len(x), len(left)), dtype=int)
    samples = np.arange(len(x))[:, None]
    for _ in range(13):
        l = left[trees, nodes]
        if (l < 0).all():
            return value[trees, nodes].mean(1)
        r = right[trees, nodes]
        col = index[trees, nodes]
        go = x[samples, col] <= cut[trees, nodes]
        nodes = np.where(l < 0, nodes, np.where(go, l, r))
    raise ValueError("Profundidad fuera de rango")


def correct(old, pred, spec, params):
    if spec["selected"] == "663C":
        return old.copy()
    ok = np.isfinite(old) & np.isfinite(pred).all((1, 2))
    result = old.copy()
    if not ok.any():
        return result
    a, b = old[ok], pred[ok]
    m = spec["selected"]
    if m in ("lineal", "combinado"):
        delta = apply(a, b, spec["linear"]) - a
    if m in ("arbol", "combinado"):
        other = forest(inputs(a, b), params)
        delta = other if m == "arbol" else (other + delta) * 0.5
    if m not in ("arbol", "lineal", "combinado"):
        raise ValueError("Calibrador no disponible")
    result[ok] = np.clip(a + delta.clip(-0.25, 0.25), 0.001, 8)
    return result

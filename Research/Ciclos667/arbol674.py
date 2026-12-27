"""Corrección acotada sobre las cifras existentes. Sin deserializar objetos de Python."""

import numpy as np


def features(old, pred, model):
    t = (old - 5.0) / 3
    basis = [t, t * t, np.maximum(t - 0.5, 0), np.maximum(t - 0.82, 0)]
    if model == "mapas":
        for j in (0, 1):
            value, score = pred[:, j].T
            delta = np.clip(value - old, -0.75, 0.75)
            basis.extend([delta, score, delta * score, delta * t])
    return np.column_stack(basis)


def apply(old, pred, card):
    if card["model"] == "663C":
        return old.copy()
    use = np.isfinite(old) & np.isfinite(pred).all((1, 2))
    x = features(old[use], pred[use], card["model"])
    change = np.clip(card["bias"] + x @ np.array(card["coeff"]), -0.25, 0.25)
    result = old.copy()
    result[use] = np.clip(old[use] + change, 0.001, 8.0)
    return result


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

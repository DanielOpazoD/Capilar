"""Reloj por vecinos de forma. Las entradas son mediciones de una sola secuencia."""

from functools import lru_cache
from pathlib import Path
import numpy as np
from datos458 import HERE

FILE = HERE / "Forma460.npz"


def shape(x):
    if x.ndim != 3 or x.shape[1:] != (38, 124) or not np.isfinite(x).all():
        raise ValueError("Se requiere una secuencia finita")
    # El déficit y el contraste central y periférico conservan información distinta.
    signal = x[:, :, [0, 6, 8, 9, 11, 12]].astype(float)
    smooth = np.pad(signal, ((0, 0), (1, 1), (0, 0)), mode="edge")
    smooth = (smooth[:, :-2] + 2 * smooth[:, 1:-1] + smooth[:, 2:]) / 4
    # Los tiempos de permanencia no requieren que la trayectoria sea monótona.
    measures = []
    for p in [0.5, 0.3, 0.2, 0.15, 0.10, 0.075, 0.05]:
        w = 1 / (1 + np.exp(np.clip((p - smooth) / 0.018, -35, 35)))
        measures.append(0.375 + 0.25 * w.sum(1))
    for m in [
        smooth[:, :6].mean(1),
        smooth[:, -4:].mean(1),
        np.abs(np.diff(signal, axis=1)).mean(1),
        smooth[:, 24:28].mean(1) - smooth[:, -4:].mean(1),
    ]:
        measures.append(m)
    blocks = smooth.reshape(len(x), 19, 2, 6).mean(2)
    return np.column_stack(
        [
            *measures,
            blocks.reshape(len(x), -1),
            x[:, 0, 26:36],
            x[:, -8:, 14:21].mean(1),
        ]
    ).astype("f")


@lru_cache
def load():
    with np.load(FILE, allow_pickle=False) as f:
        return {k: f[k] for k in f}


def apply(x, model=None):
    data = load() if model is None else model
    u = shape(x)
    data = {k: v.reshape(-1, v.shape[-1]) for k, v in data.items()}
    t = np.arange(len(data["left"]))[None, :]
    cur = np.zeros((len(u), t.size), dtype=int)
    for _ in range(16):
        idx = (t, cur)
        v = data["feature"][idx].clip(min=0)
        step = u[np.arange(len(u))[:, None], v].astype(float) <= data["threshold"][idx]
        choice = np.where(step, data["left"][idx], data["right"][idx])
        if (choice < 0).all():
            break
        cur = np.where(choice < 0, cur, choice)
    else:
        raise ValueError("Árbol inválido")
    pred = data["value"][t, cur].reshape(len(x), 3, -1).transpose(0, 2, 1)
    return [
        dict(
            event=float(row[0]),
            point=float(row[1]),
            boundary=float(row[2]),
            spread=float(sd),
        )
        for row, sd in zip(pred.mean(1), pred[:, :, 1].std(1), strict=True)
    ]


def fit(x, rows):
    from sklearn.ensemble import ExtraTreesRegressor

    z = shape(x)
    t = np.array([r["T"] or 0 for r in rows])
    good = np.array([bool(r["valid"]) for r in rows])
    trees = []
    for k, mask, target in [
        (0, good, t > 0),
        (1, good & (t > 0) & (t < 8), t),
        (2, good & (t > 0), t >= 8),
    ]:
        model = ExtraTreesRegressor(
            n_estimators=80,
            max_depth=11,
            min_samples_leaf=5,
            max_features=0.4,
            random_state=4600 + k,
            n_jobs=1,
        )
        model.fit(z[mask], target[mask].astype(float))
        trees.append([tree.tree_ for tree in model.estimators_])
    size = max(t.node_count for group in trees for t in group)
    data = {}
    for key, field in [
        ("left", "children_left"),
        ("right", "children_right"),
        ("threshold", "threshold"),
        ("feature", "feature"),
        ("value", "value"),
    ]:
        groups = np.array(
            [
                [
                    np.pad(getattr(t, field).ravel(), (0, size - t.node_count))
                    for t in group
                ]
                for group in trees
            ]
        )
        data[key] = groups
    return data

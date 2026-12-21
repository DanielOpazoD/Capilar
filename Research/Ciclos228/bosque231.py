"""Medir el riesgo condicional de equivocarse entre las tomas omitidas por el 220."""

import numpy as np


def data(a):
    return np.column_stack([a["basic"], a["physical"]]).astype("f")


def train(x, t, when, mask, base):
    from sklearn.ensemble import ExtraTreesRegressor

    err = t - when
    keep = mask & np.isfinite(t)
    target = np.column_stack(
        [err.clip(-0.65, 0.65), abs(err) < 0.5, abs(err) < 1, abs(err).clip(0, 1)]
    )
    model = ExtraTreesRegressor(
        n_estimators=112,
        n_jobs=1,
        random_state=231,
        max_depth=11,
        min_samples_leaf=7,
        max_features=0.4,
    )
    model.fit(x[keep], target[keep], sample_weight=np.where(base[keep], 0.55, 1.0))
    return model


def export(model):
    trees = [m.tree_ for m in model.estimators_]
    off = np.cumsum([0] + [v.node_count for v in trees[:-1]])
    left = np.concatenate(
        [
            np.where(v.children_left < 0, -1, v.children_left + j)
            for v, j in zip(trees, off)
        ]
    )
    right = np.concatenate(
        [
            np.where(v.children_right < 0, -1, v.children_right + j)
            for v, j in zip(trees, off)
        ]
    )
    return dict(
        roots=off,
        left=left,
        right=right,
        threshold=np.concatenate([v.threshold for v in trees]),
        feature=np.concatenate([v.feature for v in trees]),
        value=np.concatenate([v.value[:, :, 0] for v in trees]),
    )


def apply(x, model):
    x = np.asarray(x, dtype="f")
    nodes = np.broadcast_to(model["roots"], (len(x), len(model["roots"])))
    rows = np.arange(len(x))[:, None]
    for _ in range(12):
        left = model["left"][nodes]
        if (left < 0).all():
            break
        mask = x[rows, model["feature"][nodes]] <= model["threshold"][nodes]
        nodes = np.where(left < 0, nodes, np.where(mask, left, model["right"][nodes]))
    assert (model["left"][nodes] < 0).all()
    return model["value"][nodes].mean(1)

"""Frozen trees, in numeric arrays. No pickle."""

from rasgos77 import HOME, HERE, batch, records, aligned
import numpy as np
from functools import lru_cache

TRAIN = (
    "historico",
    "inicial",
    "segunda",
    "examen",
    "control",
    "ajuste",
    "repite",
    "repite2",
    "mixto",
    "lento",
)
CAL = (
    "confirmacion",
    "prueba75",
    "replica75",
    "extra75",
    "prueba76",
    "replica76",
    "extra76",
)
PAST = TRAIN + CAL
TEST = ("ciega77", "replica77")


def design(g, gpu):
    rows = aligned(records(g))
    root = HOME / "datos"
    x = np.load(root / (g + ".npy"), mmap_mode="r")
    p = np.load(root / (g + ".npz"))["p"] if gpu else None
    a = np.concatenate(
        [
            batch(rows[i : i + 256], x[i : i + 256], p[i : i + 256] if gpu else None)
            for i in range(0, len(x), 256)
        ]
    )
    return rows, a


def fit(gpu):
    from sklearn.ensemble import (
        HistGradientBoostingClassifier as Classifier,
        HistGradientBoostingRegressor as Regressor,
    )

    rows = []
    mats = []
    for g in TRAIN:
        r, a = design(g, gpu)
        rows.extend(r)
        mats.append(a)
    X = np.concatenate(mats)
    ok = np.array([r["T"] is not None for r in rows])
    y = np.array([r["T"] + r["start"] - r["q"]["start"] for r in rows if r["T"]])
    base = np.array([r["route"]["t"] for r in rows if r["T"]])
    vals = {}
    for i in range(3):
        args = dict(
            learning_rate=0.06,
            max_iter=130,
            max_leaf_nodes=10,
            min_samples_leaf=32,
            l2_regularization=3,
            early_stopping=False,
            random_state=77,
        )
        if i == 0:
            model = Classifier(**args).fit(X, ok)
        elif i == 1:
            model = Regressor(loss="absolute_error", **args).fit(X[ok], y - base)
        else:
            model = Regressor(loss="absolute_error", **args).fit(X[ok], y)
        trees = np.zeros((len(model._predictors), 19, 6))
        for j, (tree,) in enumerate(model._predictors):
            a = tree.nodes
            trees[j, : len(a)] = np.column_stack(
                [
                    a[k]
                    for k in (
                        "feature_idx",
                        "num_threshold",
                        "value",
                        "left",
                        "right",
                        "is_leaf",
                    )
                ]
            )
        v = np.array([float(model._baseline_prediction.flat[0])])
        assert np.isfinite(X).all()
        np.testing.assert_allclose(
            predict(X, trees, v), model._raw_predict(X).ravel(), atol=1.0e-7
        )
        vals[f"t{i}"] = trees
        vals[f"v{i}"] = v
    np.savez_compressed(HERE / f"capa{int(gpu)}.npz", **vals)


def predict(x, trees, v):
    out = np.full(len(x), v[0])
    # Traverse every tree at once, in small batches.
    idx = np.arange(len(trees))[None, :]
    for start in range(0, len(x), 256):
        a = x[start : start + 256]
        k = np.zeros((len(a), len(trees)), dtype=int)
        for depth in range(11):
            tab = trees[idx, k]
            leaf = tab[:, :, 5] > 0
            if leaf.all():
                break
            right = np.take_along_axis(a, tab[:, :, 0].astype(int), 1) > tab[:, :, 1]
            k = np.where(leaf, k, np.where(right, tab[:, :, 4], tab[:, :, 3])).astype(
                int
            )
        assert leaf.all()
        out[start : start + len(a)] += tab[:, :, 2].sum(1)
    return out


@lru_cache
def layer(gpu):
    with np.load(HERE / f"capa{int(gpu)}.npz") as d:
        return dict(d)


def outputs(rows, x, gpu):
    model = layer(gpu)
    logit, bias, est = [predict(x, model[f"t{i}"], model[f"v{i}"]) for i in range(3)]
    base = np.array([r["route"]["t"] for r in rows])
    return np.column_stack(
        [logit, base + bias, est, base]
        + ([x[:, -90 + j] for j in range(6)] if gpu else [])
    )


def process(gpu, groups):
    for g in groups:
        rows, x = design(g, gpu)
        a = outputs(rows, x, gpu)
        assert np.isfinite(a).all()
        np.save(HOME / "datos" / f"{g}.{int(gpu)}.npy", a)
        print(g, len(a), flush=True)


if __name__ == "__main__":
    import sys

    gpu = bool(int(sys.argv[1]))
    if len(sys.argv) == 2:
        fit(gpu)
    process(gpu, sys.argv[2:] or PAST)

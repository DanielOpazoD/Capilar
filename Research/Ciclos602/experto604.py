"""Experto complementario de residuos, entrenado solo en las familias de desarrollo."""

import sys
from functools import lru_cache

import numpy as np

from datos602 import HERE, WORK
from red604 import inputs, rows

FILE = HERE / "pesos" / "residuos.npz"


def features(x, c, r):
    # Comparar la continuidad de la señal entre ventanas y la magnitud de los cambios tardíos.
    a = x[:, 1:, 32:].reshape(len(x), 20, 5, 32).mean(2)
    h = np.concatenate(
        [
            a[
                :,
                :,
                [
                    3,
                    4,
                    5,
                    6,
                    10,
                    11,
                    12,
                    15,
                    16,
                    17,
                    18,
                    19,
                    20,
                    21,
                    23,
                    24,
                    25,
                    29,
                    31,
                ],
            ],
            c[:, 1:, 1:21],
        ],
        2,
    )
    d = np.diff(h, axis=1)
    rms = lambda v: np.sqrt(np.mean(v * v, axis=1))
    late = rms(h[:, 14:])
    early = rms(h[:, :7])
    noise = rms(np.diff(d, axis=1))
    return np.column_stack(
        (
            r["f"],
            x[:, 0, 32:39],
            noise,
            rms(d),
            rms(h),
            late,
            early,
            late / (early + 0.015),
            np.max(abs(d), axis=1) / (noise + 0.005),
            rms(d[:, 11:]) / (rms(d[:, :8]) + 0.02),
        )
    ).clip(-100, 100)


@lru_cache(None)
def load():
    with np.load(FILE) as f:
        return dict(f)


def predict(z, w=None):
    if w is None:
        w = load()
    nodes = w["nodes"]
    idx = np.tile(w["roots"], (len(z), 1))
    for _ in range(6):
        x = nodes[idx]
        left = z[np.arange(len(z))[:, None], x[:, :, 0].astype(int)] <= x[:, :, 1]
        idx = np.where(left, x[:, :, 2], x[:, :, 3]).astype(int)
    return 1 / (1 + np.exp(-w["bias"] - nodes[idx, 4].sum(1)))


def train():
    from sklearn.ensemble import HistGradientBoostingClassifier

    x, c, r = inputs("aprende")
    ok = r["valid"] & ((r["f"][:, 4] > -6) | r["base"])
    y = np.array([s["verdad"] or 0 for s in rows("aprende")])
    label = (y > 0) & (abs(r["net"] - y) < 0.5)
    z = features(x[ok], c[ok], {"f": r["f"][ok]})
    model = HistGradientBoostingClassifier(
        max_iter=180,
        max_depth=6,
        max_leaf_nodes=19,
        min_samples_leaf=27,
        learning_rate=0.085,
        l2_regularization=2.0,
        early_stopping=False,
        random_state=604,
    ).fit(z, label[ok])
    trees = []
    roots = []
    start = 0
    for (tree,) in model._predictors:
        raw = tree.nodes
        i = np.arange(len(raw))
        leaf = raw["is_leaf"].astype(bool)
        nodes = np.column_stack(
            [
                raw["feature_idx"],
                raw["num_threshold"],
                start + np.where(leaf, i, raw["left"]),
                start + np.where(leaf, i, raw["right"]),
                raw["value"],
            ]
        )
        roots.append(start)
        trees.append(nodes)
        start += len(nodes)
    w = {
        "nodes": np.concatenate(trees),
        "roots": np.asarray(roots),
        "bias": model._baseline_prediction.item(),
    }
    np.testing.assert_allclose(
        model.predict_proba(z[:2048])[:, 1], predict(z[:2048], w), atol=1e-8
    )
    np.savez_compressed(FILE, **w)
    print("Experto de residuos", z.shape, len(w["nodes"]), flush=True)


def run(name):
    x, c, r = inputs(name)
    out = np.concatenate(
        [
            predict(
                features(x[i : i + 1024], c[i : i + 1024], {"f": r["f"][i : i + 1024]})
            )
            for i in range(0, len(x), 1024)
        ]
    )
    np.save(WORK / (name + "_arbol.npy"), out)
    print(name, len(out), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name == "train":
            train()
        else:
            run(name)

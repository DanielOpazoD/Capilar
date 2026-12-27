"""Contraste no lineal. Guardar sólo los nodos necesarios para inferencia NumPy."""

import numpy as np


def fit(x, y, fold):
    from sklearn.ensemble import GradientBoostingClassifier

    models = []
    out = np.empty(len(y))
    for k in np.unique(fold):
        train = fold != k
        g = GradientBoostingClassifier(
            n_estimators=95,
            max_depth=3,
            min_samples_leaf=24,
            learning_rate=0.095,
            subsample=0.76,
            max_features=0.65,
            random_state=133 + int(k),
        )
        g.fit(x[train], y[train])
        trees = []
        for m in g.estimators_[:, 0]:
            t = m.tree_
            trees.append(
                np.column_stack(
                    [
                        t.children_left,
                        t.children_right,
                        t.feature,
                        t.threshold,
                        t.value[:, 0, 0] * g.learning_rate,
                    ]
                ).tolist()
            )
        prior = np.mean(y[train])
        model = dict(trees=trees, intercept=float(np.log(prior / (1 - prior))))
        out[~train] = predict(x[~train], model)
        np.testing.assert_allclose(
            out[~train], g.decision_function(x[~train]), atol=1.0e-6
        )
        models.append(model)
    return models, out


def predict(x, model):
    x = x.astype(np.float32)
    total = np.full(len(x), model["intercept"])
    rows = np.arange(len(x))
    for tree in model["trees"]:
        a = np.asarray(tree)
        j = np.zeros(len(x), int)
        for _ in range(3):
            left, right, axis, cut, _ = a[j].T
            j = np.where(
                left < 0, j, np.where(x[rows, axis.astype(int)] <= cut, left, right)
            ).astype(int)
        total += a[j, -1]
    return total

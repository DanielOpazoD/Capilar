"""El ajuste emplea todos los bancos ya examinados excepto el extractor Swift."""

import json

import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import GroupKFold

from arbol674 import correct, forest, inputs
from banco671 import WORK
from reloj673 import fit, load


def data():
    batches = []
    with np.load(WORK / "hist673.npz") as a:
        keep = a["g"] != "Swift"
        batches.append(tuple(a[k][keep] for k in ("f", "t", "old", "pred")))
    for split in ("cal", "test", "replica"):
        b, f, _, t, o, p, _ = load(split)
        keep = (t <= 8) & np.isfinite(o) & (b != "copia")
        batches.append(tuple(v[keep] for v in (f, t, o, p)))
    return tuple(np.concatenate(v) for v in zip(*batches, strict=True))


def learn(a, p, t):
    x = inputs(a, p)
    model = ExtraTreesRegressor(
        n_estimators=96,
        max_depth=12,
        min_samples_leaf=10,
        max_features=0.85,
        random_state=674,
        n_jobs=4,
    )
    model.fit(x, np.clip(t - a, -0.25, 0.25))
    trees = [e.tree_ for e in model.estimators_]
    size = max(tree.node_count for tree in trees)
    params = {}
    for key, attr in [
        ("left", "children_left"),
        ("right", "children_right"),
        ("index", "feature"),
        ("cut", "threshold"),
        ("value", "value"),
    ]:
        values = [getattr(tree, attr).ravel() for tree in trees]
        params[key] = np.stack(
            [np.pad(v, (0, size - len(v)), constant_values=-1) for v in values]
        )
    np.testing.assert_allclose(
        forest(x[:120], params), model.predict(x[:120]), atol=1e-9
    )
    return fit(a, p, t, "mapas"), params


def train():
    f, t, a, p = data()
    errors = {
        k: np.full_like(a, np.nan) for k in ("663C", "lineal", "arbol", "combinado")
    }
    for i, j in GroupKFold(n_splits=5).split(a, t, f):
        if np.intersect1d(f[i], f[j]).size:
            raise ValueError("Solapamiento")
        line, params = learn(a[i], p[i], t[i])
        for key, value in errors.items():
            value[j] = abs(
                correct(a[j], p[j], {"linear": line, "selected": key}, params) - t[j]
            )
    mae = {k: float(v.mean()) for k, v in errors.items()}
    best = min(mae, key=mae.get)
    line, params = learn(a, p, t)
    print(mae, best)
    card = {
        "selected": best,
        "linear": line,
        "maeCV": mae,
        "observations": len(t),
        "families": len(np.unique(f)),
    }
    np.savez_compressed(WORK / "Bosque674.npz", **params)
    (WORK / "Reloj674.json").write_text(
        json.dumps(card, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    train()

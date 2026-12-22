"""Aprender el riesgo de adelanto compartido con predicciones por campaña excluida."""

from functools import lru_cache

import numpy as np
from regla250 import measures
from senales301 import CACHE, ROOT, development

GROUPS = (149, 155, 161)
OUTPUTS = ("event", "bias", "absolute", "large", "joint", "after", "miss", "lateBias")
PATH = ROOT / "riesgo303.npz"


def design(a, e):
    t = a["t"]
    # Sin etiquetas. La concordancia entre relojes no implica ausencia de sesgo común.
    numeric = np.column_stack([e[k] for k in sorted(e)])
    diff = np.column_stack(
        [
            t - e["date"],
            t - e["cross"],
            e["fixedT"] - e["baseT"],
            e["fixedP"] - e["baseP"],
            np.abs(t - e["date"]),
            t - e["lo"],
            t - e["hi"],
            t - a["post"][:, 1],
            t - a["post"][:, 2],
            t - 8,
            e["date"] - 8,
        ]
    )
    inputs = [
        "t",
        "width",
        "late",
        "low",
        "oldlow",
        "green",
        "trust",
        "stop",
        "prior",
        "oldrisk",
        "hit238",
        "shift238",
        "sensitive",
    ]
    x = np.column_stack(
        [numeric, diff, measures(a), a["tree"], a["cv"], a["rg"], a["optical"]]
        + [a[k] for k in inputs]
    )
    if not np.isfinite(x).all():
        raise ValueError("Señal no finita")
    return x.astype(np.float32)


def responses(a, e, y):
    t = a["t"]
    d = y - t
    z = y - e["date"]
    both = (np.minimum(d, z) > 0.5) | (np.maximum(d, z) < -0.5)
    return np.column_stack(
        [
            d.clip(-1.5, 1.5),
            abs(d).clip(0, 2),
            abs(d) >= 1,
            both,
            y >= 8,
            abs(d) >= 0.5,
            z.clip(-1.5, 1.5),
        ]
    )


def forest(x, y, mask):
    from sklearn.ensemble import ExtraTreesRegressor

    model = ExtraTreesRegressor(
        n_estimators=96,
        max_features=0.55,
        min_samples_leaf=9,
        max_depth=10,
        random_state=303407,
        n_jobs=1,
    )
    return model.fit(x[mask], y[mask])


def fit(x, a, e, y, train):
    active = np.isfinite(y)
    positive = active & train & (a["t"] > 4.5)
    return [
        forest(x, active.astype(float), train),
        forest(x, responses(a, e, y), positive),
    ]


def pack(models):
    data = {}
    for i, model in enumerate(models):
        trees = [t.tree_ for t in model.estimators_]
        offsets = np.cumsum([0] + [t.node_count for t in trees[:-1]])
        data[f"roots{i}"] = offsets
        for k in ("children_left", "children_right", "feature", "threshold", "value"):
            blocks = []
            for tree, off in zip(trees, offsets):
                v = getattr(tree, k)
                if k.startswith("children"):
                    v = np.where(v < 0, -1, v + off)
                if k == "value":
                    v = v[:, :, 0]
                blocks.append(v)
            data[f"{k}{i}"] = np.concatenate(blocks)
    return data


def predict(trees, x):
    result = []
    for i in range(2):

        def get(k, i=i):
            return trees[k + str(i)]

        roots = get("roots")
        nodes = np.broadcast_to(roots, (len(x), len(roots))).copy()
        for _ in range(10):
            f = get("feature")[nodes]
            values = x[np.arange(len(x))[:, None], f.clip(0)]
            advance = np.where(
                values <= get("threshold")[nodes],
                get("children_left")[nodes],
                get("children_right")[nodes],
            )
            nodes = np.where(f >= 0, advance, nodes)
        if np.any(get("feature")[nodes] >= 0):
            raise ValueError("Profundidad de árbol incorrecta")
        result.append(get("value")[nodes].mean(1))
    return np.column_stack(result)


@lru_cache(None)
def load():
    with np.load(PATH, allow_pickle=False) as f:
        return dict(f)


def risks(a, e):
    return dict(zip(OUTPUTS, predict(load(), design(a, e)).T, strict=True))


def train():
    a, hands, _ = development()
    with np.load(CACHE / "dev.npz") as f:
        e = dict(f)
    x = design(a, e)
    g = a["g"]
    y = a["target"]
    predictions = np.full((len(y), len(OUTPUTS)), np.nan)
    assert set(np.unique(g)) == set(GROUPS + (167,))
    for held in GROUPS + (167,):
        mask = g == held
        train = (g != 167) & ~mask
        if set(hands[mask]) & set(hands[train]):
            raise ValueError("Manos repetidas")
        models = fit(x, a, e, y, train)
        predictions[mask] = np.column_stack([m.predict(x[mask]) for m in models])
        if held == 167:
            data = pack(models)
            np.testing.assert_allclose(
                predict(data, x[mask]), predictions[mask], atol=1.0e-9
            )
            np.savez_compressed(PATH, **data)
    assert np.isfinite(predictions).all()
    np.savez(CACHE / "oof.npz", **dict(zip(OUTPUTS, predictions.T, strict=True)))
    print(
        "Desarrollo fuera de campaña",
        int((g != 167).sum()),
        "calibración",
        int((g == 167).sum()),
    )


if __name__ == "__main__":
    train()

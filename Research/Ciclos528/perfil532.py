"""Segundo observador de señal, sin las probabilidades de las redes."""

from functools import lru_cache
import numpy as np
from cierre532 import signals, fit
from rutas532 import HERE


def vector(a):
    n = int(a[:, -1].sum())
    if n < 12 or not a[:n, -1].all():
        return np.zeros(88)
    local, ref, lum = signals(a[:n])
    y = np.median(local, 1)
    f = fit(y, n)
    v = [f[k] for k in ("tau", "sse", "bic", "ratio", "base", "amplitude")]
    v.extend(
        [
            np.median(a[2:n, 39]),
            np.median(a[2:n, 40]),
            np.std(np.diff(lum[2:])),
            np.std(np.diff(ref[2:])),
        ]
    )
    # Las diferencias espaciales eliminan una ganancia común. El centro y el anillo se contrastan en varias escalas temporales.
    for z in (local, local + ref[:, None]):
        for k in (4, 7, 10):
            before = z[n - k : n - k + 2].mean(0)
            change = before - z[-2:].mean(0)
            v.extend(np.percentile(change, [10, 50, 90]))
            v.extend([np.mean(change > 0), np.std(change)])
        end = z[-3:].mean(0)
        v.extend([end.mean(), end.std(), end[4] - np.mean(end[[0, 2, 6, 8]])])
        for signal in (z.mean(1), np.median(z, 1), z[:, [1, 3, 4, 5, 7]].mean(1)):
            d = np.diff(signal[2:])
            v.extend(
                [
                    np.median(d[-4:]),
                    np.std(d[-5:]),
                    np.median(d[-8:-4]),
                    np.max(d),
                    np.min(d),
                    d.mean(),
                    np.std(d),
                ]
            )
    return np.asarray(v, "f")


def learn():
    from sklearn.ensemble import ExtraTreesClassifier
    from datos530 import read_groups

    x, rows = read_groups("ajusteA", "ajusteB")
    y = [float(r["T"] is not None and r["T"] <= r["available"]) for r in rows]
    X = np.stack([vector(a) for a in x])
    model = ExtraTreesClassifier(
        n_estimators=192,
        min_samples_leaf=4,
        max_depth=10,
        max_features=18,
        random_state=532,
        n_jobs=4,
    ).fit(X, y)
    trees = []
    offset = []
    for tree in model.estimators_:
        t = tree.tree_
        offset.append(sum(map(len, trees)))
        trees.append(
            np.column_stack(
                [
                    t.feature,
                    t.threshold,
                    t.children_left,
                    t.children_right,
                    t.value[:, 0, 1] / t.value[:, 0].sum(1),
                ]
            )
        )
    np.savez_compressed(
        HERE / "Bosque532.npz", nodes=np.concatenate(trees), offset=offset
    )
    assert np.max(abs(score(x) - model.predict_proba(X)[:, 1])) < 1e-6


@lru_cache(None)
def forest():
    with np.load(HERE / "Bosque532.npz") as f:
        return f["nodes"], f["offset"]


def score(x):
    nodes, offset = forest()
    v = np.stack([vector(a) for a in x])
    i = np.broadcast_to(offset, (len(v), len(offset)))
    for _ in range(10):
        f, t, l, r, _ = nodes[i].transpose(2, 0, 1)
        child = np.where(v[np.arange(len(v))[:, None], f.astype(int)] <= t, l, r)
        i = np.where(l < 0, i, offset + child.astype(int))
    assert (nodes[i, 2] < 0).all()
    return nodes[i, 4].mean(1)


if __name__ == "__main__":
    learn()

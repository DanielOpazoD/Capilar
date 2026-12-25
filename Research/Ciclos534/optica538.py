"""Estimadores ópticos explícitos. Ningún horizonte recibe datos posteriores a su corte."""

from functools import lru_cache
import numpy as np
from rutas538 import HERE

WINDOWS = ("corto", 1, 2, 3, 5)


def endpoint(m, k):
    return m["post"] if k == "corto" else float(k)


def length(a, m, k):
    valid = np.flatnonzero(
        (a[:, 140] > 0) & (a[:, 140] <= endpoint(m, k) + m["pre"] - m["onset"] + 1e-5)
    )
    return int(valid[-1] + 1) if len(valid) else 0


@lru_cache(None)
def shape(n):
    t = np.arange(7, n + 7) / 30
    times = np.linspace(0.46, 5.3, 102)
    curve = np.exp(-np.log(10) * t[None, :] / times[:, None])
    model = np.vstack([curve, -t, np.maximum(curve, 0.11)])
    centered = model - model.mean(1, keepdims=True)
    return times, model, centered, (centered**2).sum(1).clip(0.000001)


def fit(y):
    # Omitir la fase de posible oclusión hasta 0,47 s.
    n = len(y)
    times, u, _, _ = shape(n)
    u = u[:, 7:]
    c = u - u.mean(1, keepdims=True)
    b = y[7:]
    amp = np.maximum(0, (c @ b) / (c * c).sum(1).clip(1e-8))
    mean = b.mean() - amp * u.mean(1)
    loss = np.mean((amp[:, None] * u + mean[:, None] - b) ** 2, 1) + 1e-6
    j = np.argmin(loss[: len(times)])
    e = loss[j]
    return [
        times[j],
        np.sqrt(e),
        np.log(loss[len(times)] / e),
        np.log(loss[len(times) + 1 :].min() / e),
        mean[j],
        amp[j],
    ]


def traces(a):
    rgb = a[:, :99].reshape(-1, 33, 3).clip(6)
    # Corrección gamma aproximada y dos razones de color independientes.
    z = 2.4 * np.log(rgb / 255 + 0.055)
    color = z[:, :, :2] - z[:, :, 2:]
    ref = np.median(color[:, 25:], 1)
    good = a[:, 99:124] > 0.35
    weights = good.astype("f") + 0.025
    rel = color[:, :25] - ref[:, None, :]
    sig = (rel * weights[:, :, None]).sum(1) / weights.sum(1, keepdims=True)
    return sig, rel, ref


def optical(a, n):
    if n < 19 or np.any(a[:n, 140] <= 0):
        return None
    a = a[:n]
    sig, local, ref = traces(a)
    v = local[:, :, 1]
    d = v[7:11].mean(0) - v[-4:].mean(0)
    y = sig[:, 1]
    clock = fit(y)
    early = fit(y[:-5])[0]
    snr = np.std(np.diff(y[7:], 2))
    delta = np.array(
        [
            np.median(d),
            np.mean(d > 0.022),
            np.mean(a[7:, 132]),
            np.mean(a[7:, 99:124]),
            np.median(a[7:, 133]),
            np.std(np.diff(ref[:, 1])),
            snr,
            abs(early - clock[0]),
        ]
    )
    desc = [*clock, *delta]
    for ch in (
        y,
        sig[:, 0],
        np.median(v, 1),
        np.median(v[:, [6, 7, 8, 11, 12, 13, 16, 17, 18]], 1),
        y + ref[:, 1],
    ):
        diff = np.diff(ch[7:])
        desc.extend(
            [
                np.mean(ch[-4:]),
                np.std(ch[-6:]),
                np.mean(diff[-6:]),
                np.std(diff[-6:]),
                np.mean(diff[-11:-5]),
                np.std(diff),
                np.mean(diff),
                np.mean(diff < 0),
            ]
        )
    for w in (6, 10, 15):
        fall = v[-w : -w + 3].mean(0) - v[-3:].mean(0)
        desc.extend([fall.mean(), fall.std(), np.mean(fall > 0), np.mean(fall * d)])
    return np.asarray(desc, "f")


def matrix(x, meta):
    v = []
    for k in WINDOWS:
        for a, m in zip(x, meta):
            o = optical(a, length(a, m, k))
            v.append(np.zeros(66, "f") if o is None else o)
    return np.array(v).reshape(len(WINDOWS), len(meta), 66)


@lru_cache(None)
def forest():
    with np.load(HERE / "Arboles538.npz") as f:
        return f["nodes"], f["offset"]


def score(v):
    nodes, offset = forest()
    ix = np.broadcast_to(offset, (len(v), len(offset)))
    for _ in range(11):
        f, t, l, r, _ = nodes[ix].transpose(2, 0, 1)
        child = np.where(v[np.arange(len(v))[:, None], f.astype(int)] <= t, l, r)
        ix = np.where(l < 0, ix, offset + child.astype(int))
    assert (nodes[ix, 2] < 0).all()
    return nodes[ix, 4].mean(1)


def learn():
    from sklearn.ensemble import ExtraTreesClassifier
    from datos536 import read_groups

    x, m = read_groups(["A", "B"])
    a = matrix(x, m).reshape(-1, 66)
    y = [
        float(r["T"] is not None and r["T"] <= endpoint(r, k))
        for k in WINDOWS
        for r in m
    ]
    model = ExtraTreesClassifier(
        n_estimators=160,
        min_samples_leaf=7,
        max_depth=11,
        max_features=18,
        random_state=538,
        n_jobs=6,
    ).fit(a, y)
    nodes = []
    offset = []
    for tree in model.estimators_:
        t = tree.tree_
        offset.append(sum(map(len, nodes)))
        nodes.append(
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
        HERE / "Arboles538.npz", nodes=np.concatenate(nodes), offset=offset
    )
    assert np.max(abs(score(a) - model.predict_proba(a)[:, 1])) < 1e-6


if __name__ == "__main__":
    learn()

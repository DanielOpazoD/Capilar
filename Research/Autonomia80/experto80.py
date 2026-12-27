"""Admisión y datación separadas. Modelos numéricos sin pickle."""

import json
from functools import lru_cache

import numpy as np
from modelo77 import predict as tree

from capas80 import features
from inferir80 import HERE, HOME


def fit(x, c, t):
    from sklearn.ensemble import HistGradientBoostingClassifier as Classifier
    from sklearn.ensemble import HistGradientBoostingRegressor as Regressor
    from sklearn.linear_model import LogisticRegression

    cross = (t > 0) & (t <= 9.9)
    mu = x.mean(0)
    sd = x.std(0).clip(0.001)
    lin = LogisticRegression(alpha=130, max_iter=600).fit(
        ((x - mu) / sd).clip(-4, 4), cross
    )
    out = dict(mu=mu, sd=sd, b=lin.coef_[0], inter=lin.intercept_)
    for i in range(5):
        args = dict(
            max_iter=100,
            learning_rate=0.062,
            max_leaf_nodes=8,
            max_depth=4,
            min_samples_leaf=25,
            l2_regularization=3,
            early_stopping=False,
            random_state=8080 + i,
        )
        if i == 0:
            model = Classifier(**args).fit(x, cross)
        if i == 1:
            model = Classifier(**args).fit(x, cross & (abs(c[:, 1] - t) < 0.65))
        if i == 2:
            model = Regressor(loss="absolute_error", **args).fit(x[cross], t[cross])
        if i == 3:
            model = Regressor(loss="absolute_error", **args).fit(
                x[cross], (t - c[:, 1])[cross]
            )
        if i == 4:
            slow = cross & (t > 5.4)
            model = Regressor(loss="absolute_error", **args).fit(x[slow], t[slow])
        trees = np.zeros((args["max_iter"], 15, 6))
        for j, (tr,) in enumerate(model._predictors):
            nodes = tr.nodes
            trees[j, : len(nodes)] = np.column_stack(
                [
                    nodes[k]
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
        v = model._baseline_prediction.ravel()
        np.testing.assert_allclose(
            tree(x, trees, v), model._raw_predict(x).ravel(), atol=1e-7
        )
        out[f"t{i}"] = trees
        out[f"v{i}"] = v
    return out


def votes(x, c, m):
    linear = (((x - m["mu"]) / m["sd"]).clip(-4, 4) @ m["b"]) + m["inter"][0]
    event, close, reg, delta, slow = [tree(x, m[f"t{i}"], m[f"v{i}"]) for i in range(5)]
    prob, mean, med, mode, peak, width, median, scatter = c.T
    direct = np.where((reg >= 5.95) & (mean >= 5.65), slow, reg)
    clocks = np.column_stack([median, mean + delta, reg, direct, 0.5 * (med + mode)])
    value = np.median(clocks, axis=1)
    distance = clocks.std(1)
    return np.column_stack(
        [
            value,
            event,
            linear,
            close,
            prob,
            peak,
            width,
            scatter,
            distance,
            reg,
            mean + delta,
            direct,
        ]
    )


def confidence(v):
    t, event, linear, close, p, peak, w, std, d, *_ = v.T
    score = (
        0.52 * event
        + 0.48 * linear
        + 1.32 * close
        + 1.1 * p
        + 4.9 * peak
        - 3.45 * w
        - 3.0 * std
        - d
    )
    quality = (
        (p > 0.5) & (peak > 0.28) & (std < 0.65) & (d < 0.46) & (t >= 1) & (t <= 9.55)
    )
    return score, quality


@lru_cache
def weights():
    with np.load(HERE / "experto.npz") as f:
        return dict(f)


def propose(p, f):
    v = votes(*features(p, f), weights())
    score, quality = confidence(v)
    return np.column_stack([v[:, 0], score, quality, v[:, 4:9]])


def accept(start, z, rule):
    if z is None:
        return None, "sin seguimiento"
    if not z[2]:
        return None, "desacuerdo o baja señal"
    if z[1] <= rule["cut"]:
        return None, "evidencia insuficiente"
    return dict(
        t90=float(z[0]), onset=float(start), at=float(start + 9.9)
    ), "reloj espacial"


def develop():
    with np.load(HOME / "salida.npz") as bank:
        y = bank["y"]
        x, c = features(bank["p"], bank["f"])
    t = np.where(y[:, 3] > 0, y[:, 3] + y[:, 1] - y[:, 2], -1)
    # Last 200 hands set the common threshold for both durations.
    train = y[:, 0] < 3610000 + 1
    assert len(set(y[train, 0]) & set(y[~train, 0])) == 0
    m = fit(x[train], c[train], t[train])
    np.savez_compressed(HERE / "experto.npz", **m)
    weights.cache_clear()
    v = votes(x, c, m)
    a, b = confidence(v)
    neg = (t <= 0) | (t > 9.9)
    cal = (~train) & b & neg
    threshold = float(a[cal].max() + 0.15)
    select = (~train) & b & (a > threshold)
    assert not (select & neg).any()
    rule = dict(
        cut=threshold,
        margin=0.15,
        train=int(train.sum()),
        calibration=int((~train).sum()),
        controls=int(cal.sum()),
        accepted=int(select.sum()),
        errors=abs(v[select, 0] - y[select, 3]).tolist(),
    )
    (HERE / "Politica.json").write_text(json.dumps(rule, indent=1))
    np.savez(HOME / "estudio.npz", v=v, y=y, t=t, train=train)
    print(rule)


if __name__ == "__main__":
    develop()

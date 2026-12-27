"""Especialista de tiempo y clasificador de cruce. Los controles nunca dan una etiqueta temporal."""

from functools import lru_cache
import numpy as np
from modelo77 import predict as tree
from datos79 import TRAIN, DEV, CAL, bank, clocks, HOME, HERE
from puerta78 import quality


def fit(proxy=False):
    from sklearn.ensemble import HistGradientBoostingClassifier as Classifier
    from sklearn.ensemble import HistGradientBoostingRegressor as Regressor

    r, x, p = bank(TRAIN, proxy)
    c = clocks(p)
    t = np.array([a["T"] + a["start"] - a["q"]["start"] if a["T"] else -1 for a in r])
    cross = (t > 0) & (t <= 9.9)
    slow = cross & (t >= 5.5)
    from sklearn.linear_model import LogisticRegression

    # Voto regularizado sobre los descriptores ópticos y los resúmenes por familia.
    basis = x[:, :-58]
    mu = basis.mean(0)
    sd = basis.std(0).clip(1e-4)
    lin = LogisticRegression(alpha=100, max_iter=900).fit(
        ((basis - mu) / sd).clip(-4, 4), cross
    )
    out = dict(mu=mu, sd=sd, b=lin.coef_[0], inter=lin.intercept_)
    for i in range(5):
        args = dict(
            max_iter=135,
            learning_rate=0.066,
            max_leaf_nodes=9,
            max_depth=5,
            min_samples_leaf=28,
            l2_regularization=4,
            early_stopping=False,
            random_state=7901 + i,
        )
        if i == 0:
            model = Classifier(**args).fit(x, cross)
        if i == 1:
            model = Classifier(**args).fit(x, slow)
        if i == 2:
            model = Regressor(loss="absolute_error", **args).fit(x[cross], t[cross])
        if i == 3:
            model = Regressor(loss="absolute_error", **args).fit(
                x[slow], (t - c[:, 2])[slow]
            )
        if i == 4:
            model = Regressor(loss="absolute_error", **args).fit(x[slow], t[slow])
        trees = np.zeros((args["max_iter"], 17, 6))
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
        value = model._baseline_prediction.ravel()
        np.testing.assert_allclose(
            tree(x, trees, value), model._raw_predict(x).ravel(), atol=1e-7
        )
        out[f"t{i}"] = trees
        out[f"v{i}"] = value
    np.savez_compressed((HOME if proxy else HERE) / "experto.npz", **out)
    weights.cache_clear()


@lru_cache
def weights(proxy):
    with np.load((HOME if proxy else HERE) / "experto.npz") as f:
        return dict(f)


def predict(x, p, proxy=False):
    m = weights(proxy)
    return np.column_stack(
        [tree(x, m[f"t{i}"], m[f"v{i}"]) for i in range(5)] + [clocks(p)]
    )


def vote(x, p, proxy=False):
    m = weights(proxy)
    linear = (((x[:, :-58] - m["mu"]) / m["sd"]).clip(-4, 4) @ m["b"]) + m["inter"]
    a, b, reg, delta, sreg, e, mean, med, mode, peak, width, sm, so, lower, std, low = (
        predict(x, p, proxy).T
    )
    votes = np.column_stack([med, mode, reg, sreg, med + delta])
    center = np.median(votes, axis=1)
    spread = votes.std(1)
    score = a + b + 1.2 * lower - 1.4 * spread - std + 0.6 * peak + linear
    return np.column_stack(
        [
            center,
            score,
            reg,
            peak,
            lower,
            spread,
            e,
            med,
            mode,
            sreg,
            med + delta,
            linear,
            a,
            b,
        ]
    )


def status(q, v):
    if v is None:
        return "sin perfil"
    if not quality(q):
        return "calidad"
    t, score, reg, peak, lower, spread = v[:6]
    if reg < 5.55 or not 5.8 <= t <= 9.55:
        return "otro tiempo"
    if peak <= 0.27 or lower < 0.38:
        return "evidencia débil"
    if spread >= 0.53:
        return "relojes discordantes"
    return "elegible"


def accept(old, q, v, rule):
    if old:
        return old, "heredada"
    cause = status(q, v)
    if cause != "elegible":
        return None, cause
    if v[1] <= rule["cut"]:
        return None, "control óptico"
    return dict(
        onset=q["start"],
        at=q["start"] + 9.90,
        reviewAt=q["start"] + 9.90,
        t90=float(v[0]),
    ), "adicional"


def calibrate(proxy=False):
    import json

    rows, x, p = bank(DEV + CAL, proxy)
    z = vote(x, p, proxy)
    eligible = [
        (r, v)
        for r, v in zip(rows, z, strict=True)
        if not r["prior"] and status(r["q"], v) == "elegible"
    ]
    neg = [
        v[1]
        for r, v in eligible
        if not r["T"] or r["start"] + r["T"] > r["q"]["start"] + 9.90
    ]
    if not neg:
        raise ValueError("Sin controles para calibrar")
    cut = float(max(neg)) + 0.10
    errors = [abs(float(v[0]) - r["T"]) for r, v in eligible if v[1] > cut]
    rule = dict(
        cut=cut, margin=0.10, controls=len(neg), eligible=len(eligible), errors=errors
    )
    ((HOME if proxy else HERE) / "Politica.json").write_text(json.dumps(rule, indent=1))
    print(rule, flush=True)


if __name__ == "__main__":
    import sys

    proxy = "--proxy" in sys.argv
    fit(proxy)
    calibrate(proxy)

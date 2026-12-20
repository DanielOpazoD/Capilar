"""Selector con solo observaciones de una toma. Nunca recibe nombre, duración asignada o pareja."""

import numpy as np
import json
from functools import lru_cache
from rasgos77 import optical, describe, summarize
from modelo77 import predict as tree
from inferir78 import HERE, HOME, load, predict, device
from referencia78 import TRAIN, CAL, entrada, match


def design(x, p):
    blocks = []
    for j in range(0, len(x), 256):
        a = x[j : j + 256].astype("f")
        # Contrast against nearby anatomy, in the center and edge independently.
        g = a[..., 1] - a[..., 7]
        local = a[..., 1] - a[..., 4]
        chrom = a[..., 18]
        v = []
        for c in (g, local, chrom):
            for sub in (c[:, :, :5], c[:, :, 5:]):
                u = np.median(sub, axis=2)
                start = np.median(u[:, :4], axis=1)
                last = np.median(u[:, -5:], axis=1)
                scale = np.median(abs(np.diff(u, axis=1)), axis=1) + 0.5
                v.extend(
                    [
                        start,
                        last,
                        (start - last) / scale,
                        (0.1 * start - last) / scale,
                        np.min(u, axis=1),
                        np.std(u[:, -6:], axis=1),
                    ]
                )
        blocks.append(np.column_stack([optical(a), *v]))
    return np.column_stack([np.vstack(blocks), summarize(p)])


def fit(x, labels):
    from sklearn.ensemble import (
        HistGradientBoostingClassifier as Classifier,
        HistGradientBoostingRegressor as Regressor,
    )

    ok = labels > 0
    args = dict(
        max_iter=100,
        max_leaf_nodes=7,
        max_depth=5,
        min_samples_leaf=40,
        l2_regularization=4,
        learning_rate=0.065,
        random_state=784,
        early_stopping=False,
    )
    models = [
        Classifier(**args).fit(x, ok),
        Regressor(loss="absolute_error", **args).fit(x[ok], labels[ok]),
    ]
    out = {}
    for i, model in enumerate(models):
        trees = np.zeros((len(model._predictors), 13, 6))
        for j, (tr,) in enumerate(model._predictors):
            a = tr.nodes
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
        intercept = model._baseline_prediction.ravel()
        np.testing.assert_allclose(
            tree(x, trees, intercept), model._raw_predict(x).ravel(), atol=1.0e-7
        )
        out[f"t{i}"] = trees
        out[f"v{i}"] = intercept
    np.savez_compressed(HERE / "selector.npz", **out)
    weights.cache_clear()


@lru_cache
def weights():
    with np.load(HERE / "selector.npz") as d:
        return dict(d)


def proposals(a, p):
    m = weights()
    logit, t = [tree(a, m[f"t{i}"], m[f"v{i}"]) for i in range(2)]
    # Across families, demand a concentrated temporal mode and a favorable lower vote.
    v = describe(p.mean(1))
    lower = np.quantile(1 - p[:, :, 38], 0.2, axis=1)
    mode = v[:, 3]
    conf = logit + 1.5 * lower + v[:, 4] - 0.5 * np.abs(mode - t)
    point = np.where(abs(mode - t) <= 0.6, (mode + t) / 2, mode)
    return np.column_stack([point, conf, lower, v[:, 4], abs(mode - t), v[:, 0], t])


def quality(q):
    return (
        q
        and not q["interrupted"]
        and q["support"] >= 10
        and q["regions"] >= 8
        and q["clip"] <= 0.20
        and q["quality"] >= 0.70
        and q["delta"] <= 0.32
    )


def eligible(q, v):
    t, score, lower, peak, gap, mass, reg = v
    return bool(
        quality(q) and lower > 0.42 and peak > 0.30 and gap < 0.9 and 1 <= t <= 9.55
    )


def accept(old, q, v, had, policy):
    if old or v is None or not eligible(q, v):
        return old
    if v[1] <= policy[str(int(had))]["cut"]:
        return None
    return dict(
        at=q["start"] + 9.9,
        onset=q["start"],
        reviewAt=q["start"] + 9.9,
        t90=float(v[0]),
    )


def calibrate():
    models = load(device())
    inputs = []
    targets = []
    for g in TRAIN + CAL:
        m = entrada(g)
        rows = match(g, m)
        x = m["x"]
        p = predict(models, x)
        a = design(x, p)
        assert np.isfinite(a).all()
        np.savez(HOME / f"{g}-78.npz", p=p, a=a)
        if g in TRAIN:
            inputs.append(a)
            targets.extend(
                [r["T"] + r["start"] - r["q"]["start"] if r["T"] else -1 for r in rows]
            )
        print("Perfiles", g, len(rows), flush=True)
    fit(np.vstack(inputs), np.array(targets))
    neg = [[], []]
    pos = [[], []]
    for g in CAL + TRAIN:
        m = entrada(g)
        with np.load(HOME / f"{g}-78.npz") as data:
            values = proposals(data["a"], data["p"])
        for r, v, had in zip(match(g, m), values, m["had74"], strict=True):
            if r["prior"] or not eligible(r["q"], v):
                continue
            if not r["T"] or r["start"] + r["T"] > r["q"]["start"] + 9.9:
                neg[int(had)].append(float(v[1]))
            elif g in CAL:
                pos[int(had)].append([float(v[1]), float(abs(r["T"] - v[0]))])
    policy = {}
    for k in (0, 1):
        cut = max(neg[k], default=1.0e6) + 0.15
        policy[str(k)] = dict(
            cut=cut, controls=len(neg[k]), rescues=[e for c, e in pos[k] if c > cut]
        )
    print(policy, flush=True)
    (HERE / "Politica.json").write_text(json.dumps(policy, indent=1))


if __name__ == "__main__":
    calibrate()

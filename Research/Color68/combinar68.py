"""Reloj complementario. Material reconstruido, color observado y tendencia de los tres canales."""

from functools import lru_cache

import numpy as np
from relevo67 import read, tree

from banco68 import HERE, ROOT

FILE = HERE / "pesos/fusion.npz"


def profile(times, pix, rest, signal, residual, q, legacy, noise):
    # Todos los datos ya fueron recortados a la primera ventana de decisión.
    initial = (times >= 0.66) & (times < 1.5)
    tail = times >= 8.8
    raw = np.log(pix + 8.0) - np.log(rest[None] + 8.0)
    chrom = (raw[..., 1] - raw[..., 0]) * 100.0
    core = chrom[:, :5].mean(1)
    limb = chrom[:, 21:36].mean(1)
    side = chrom[:, 13:21].mean(1)
    diff = core - side
    corrected = core - 0.65 * limb
    mid = signal[:, :5, 1:].mean((1, 2))
    ring = signal[:, 5:, 1:].mean((1, 2))
    curve = np.stack(
        (
            core,
            limb,
            diff,
            corrected,
            mid,
            ring,
            mid - ring,
            noise.mean((0, 2)),
            residual.mean(0),
            q[..., 3].mean(0),
            legacy[..., 3].mean(0),
            q[..., 0].mean(0),
            legacy[..., 1].mean(0),
            signal[..., 1].std(1),
            raw[:, :13, 0].mean(1) * 100.0,
            np.median(chrom[:, :13], 1),
        ),
        1,
    )
    values = curve[initial].mean(0)
    end = curve[tail].mean(0)
    result = [values, end, curve[tail].std(0)]
    for t in (1.7, 2.4, 3.2, 4.0, 4.8, 5.6, 6.4, 7.2, 8.0, 8.8):
        pick = (times >= t - 0.39) & (times <= t + 0.39)
        group = curve[pick]
        level = group.mean(0)
        result.extend(
            [level, (level - end)[:7] / np.maximum(1.0, values[:7] - end[:7]), group.std(0)[:7]]
        )
    for t in (3.0, 5.5, 6.5, 7.5):
        pick = times >= t
        x = times[pick] - times[pick].mean()
        v = curve[pick]
        slope = x @ v / (x @ x)
        result.extend([slope, (v - x[:, None] * slope).std(0)])
    for t in (4.0, 6.0, 7.5, 8.8):
        pick = (times >= t) & (times < t + 1.0)
        result.extend([q[:, pick].mean(1).ravel(), legacy[:, pick, 1:].mean(1).ravel()])
    features = np.concatenate(result)
    if not np.isfinite(features).all():
        raise ValueError("Perfil incompleto")
    return features


def grow():
    from sklearn.ensemble import ExtraTreesClassifier, ExtraTreesRegressor
    from sklearn.linear_model import Ridge

    from evidencia68 import examples

    dataset = read(ROOT / "puente.json")
    signals = []
    goals = []
    status = []
    for row, args in examples("puente", dataset):
        from evidencia68 import build

        trial = build(*args, 0.0)
        if trial is None:
            continue
        signals.append(trial["features"])
        goals.append(row["T"] or -1.0)
        status.append(row["T"] is not None and row["T"] + row["start"] <= trial["at"])
    x = np.stack(signals)
    labels = np.array(goals)
    y = np.array(status)
    positive = labels > 0
    assert len(dataset) == 2112 and positive.sum() > 500
    trees = {}
    for k, model, sel, target in (
        (
            "cruce",
            ExtraTreesClassifier(
                n_estimators=256,
                min_samples_leaf=4,
                max_features=0.15,
                max_depth=13,
                random_state=6840,
                n_jobs=5,
            ),
            np.ones(len(x), bool),
            y,
        ),
        (
            "tiempo",
            ExtraTreesRegressor(
                n_estimators=256,
                min_samples_leaf=3,
                max_features=0.25,
                max_depth=12,
                random_state=6841,
                n_jobs=5,
            ),
            positive,
            labels,
        ),
    ):
        model.fit(x[sel], target[sel])
        nodes = [a.tree_ for a in model.estimators_]
        width = max(a.node_count for a in nodes)
        for key in ("children_left", "children_right", "feature", "threshold", "value"):
            a = np.zeros((len(nodes), width), dtype="d" if key in ("threshold", "value") else "i")
            for j, node in enumerate(nodes):
                v = getattr(node, key)
                if key == "value":
                    v = v[:, 0, :]
                    v = v[:, 1] / v.sum(1) if k == "cruce" else v[:, 0]
                a[j, : len(v)] = v
            trees[k + "_" + key] = a
        check = model.predict_proba(x)[:, 1] if k == "cruce" else model.predict(x)
        np.testing.assert_allclose(tree(trees, k, x), check, atol=1.0e-7)
    center = x[positive].mean(0)
    scale = x[positive].std(0).clip(0.003)
    model = Ridge(alpha=185).fit((x[positive] - center) / scale, labels[positive])
    np.savez_compressed(
        FILE, **trees, center=center, scale=scale, slope=model.coef_, intercept=model.intercept_
    )
    print("Fusión", x.shape, positive.sum())


@lru_cache(maxsize=1)
def load():
    with np.load(FILE, allow_pickle=False) as f:
        return dict(f)


def fill(votes):
    selected = [v for v in votes if v is not None]
    if not selected:
        return votes
    m = load()
    x = np.stack([v.pop("features") for v in selected])
    p = tree(m, "cruce", x)
    t = tree(m, "tiempo", x)
    linear = ((x - m["center"]) / m["scale"]) @ m["slope"] + m["intercept"]
    for v, a, b, c in zip(selected, p, t, linear, strict=True):
        v.update(prob=float(a), reg=float(b), linear=float(c))
    return votes


if __name__ == "__main__":
    grow()

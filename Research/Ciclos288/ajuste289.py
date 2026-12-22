"""Dos estimadores de déficit de color con testigos disjuntos. Sin reloj absoluto."""

from pathlib import Path

import numpy as np

from espacio288 import chunks, corrected

ROOT = Path(__file__).resolve().parent
REFS = ("falange", "halo")


def train():
    from reticula264 import labels, raw
    from sklearn.ensemble import HistGradientBoostingRegressor

    y = labels("train")
    x = raw("train")
    assert len(x) == len(y) == 5709
    for ref in REFS:
        xx = np.concatenate([corrected(m, ref)[0] for m in chunks(x)])
        design = xx.reshape(-1, xx.shape[-1])
        target = y.ravel()
        reg = HistGradientBoostingRegressor(
            max_iter=110,
            max_leaf_nodes=23,
            min_samples_leaf=100,
            l2_regularization=2,
            learning_rate=0.08,
            random_state=289,
            early_stopping=False,
        )
        reg.fit(design, target, sample_weight=1 + 3 * (np.abs(target - 0.10) < 0.08))
        # Guardar solo coeficientes, umbrales y ramas. No cargar objetos Python.
        trees = [stage[0].nodes for stage in reg._predictors]
        weights = {
            "initial": reg._baseline_prediction.item(),
            "lengths": [len(t) for t in trees],
        }
        for name in (
            "feature_idx",
            "num_threshold",
            "left",
            "right",
            "is_leaf",
            "value",
        ):
            weights[name] = np.concatenate([t[name] for t in trees])
        test = design[::53]
        np.testing.assert_allclose(
            predict(test, weights), reg.predict(test), atol=1.0e-8
        )
        np.savez_compressed(ROOT / (ref + ".npz"), **weights)
        print(ref, design.shape, flush=True)


def predict(x, w):
    if not np.isfinite(x).all():
        raise ValueError("Diseño no finito")
    index = np.arange(len(x))
    pred = np.full(len(x), float(w["initial"]))
    start = 0
    for n in w["lengths"]:
        idx = np.full(len(x), start)
        active = index
        while len(active):
            nodes = idx[active]
            left = x[active, w["feature_idx"][nodes]] <= w["num_threshold"][nodes]
            idx[active] = start + np.where(left, w["left"][nodes], w["right"][nodes])
            active = active[w["is_leaf"][idx[active]] == 0]
        pred += w["value"][idx]
        start += int(n)
    return pred


def models():
    return [dict(np.load(ROOT / (r + ".npz"), allow_pickle=False)) for r in REFS]


if __name__ == "__main__":
    train()

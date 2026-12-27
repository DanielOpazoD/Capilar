"""Del orden de los pares al nivel de evidencia de una sola toma."""

import argparse
import json
from pathlib import Path

import numpy as np
from entrenar_selector630 import export
from fusion639 import fuse
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
)
from sklearn.linear_model import LogisticRegression

from banco644 import CAMERAS, WORK, cached, rows
from fusion647 import KEYS, design, load_observations

SERIES = [p + c for p in ("e642", "f642") for c in CAMERAS]


def bank_data(bank):
    if bank not in SERIES:
        raise ValueError("Partición no autorizada para entrenar")
    a, f, g, h = cached(bank)
    d = fuse(a, f, g, h)
    x, t, valid = design(f, g, h, d, *load_observations(bank))
    label = rows(bank)
    truth = np.asarray([v["verdad"] or 0.0 for v in label])
    kind = np.asarray([v["caso"] for v in label])
    group = np.asarray([v["grupo"] for v in label])
    target = np.flatnonzero(kind == "llega")
    first = []
    second = []
    for case in ("mixta", "sombra", "giro", "pendiente"):
        competitor = np.flatnonzero(kind == case)
        if not np.array_equal(group[target], group[competitor]):
            raise ValueError("Contrastes incompatibles")
        s = valid[target] & valid[competitor]
        first.extend(target[s])
        second.extend(competitor[s])
    return x[valid], t[valid], truth[valid], kind[valid], x[first], x[second]


def train(dest):
    batches = [bank_data(b) for b in SERIES]
    x, t, y, case, p, n = [np.concatenate(v) for v in zip(*batches, strict=True)]
    yes = y > 0
    cfg = dict(
        max_iter=135,
        learning_rate=0.065,
        max_leaf_nodes=11,
        min_samples_leaf=38,
        l2_regularization=2.0,
        early_stopping=False,
        random_state=647,
    )
    gate = HistGradientBoostingClassifier(**cfg).fit(x, yes)
    # Segunda opinión específica sobre una mezcla de luz y déficit del tejido.
    pair = yes | (case == "mixta")
    dichotomy = HistGradientBoostingClassifier(**cfg).fit(x[pair], yes[pair])
    residual = HistGradientBoostingRegressor(loss="absolute_error", **cfg)
    residual.fit(x[yes], (y[yes] - t[yes]).clip(-0.8, 0.8))
    # Enseñar a ordenar cada llegada frente a controles de la misma familia.
    # La salida lineal de una observación no es una probabilidad calibrada.
    both = np.vstack((p, n))
    center = np.median(both, axis=0)
    scale = np.maximum(np.std(both, axis=0), 1e-5)
    contrast = ((p - center) / scale).clip(-4, 4) - ((n - center) / scale).clip(-4, 4)
    order = LogisticRegression(fit_intercept=False, C=0.01, max_iter=500)
    order.fit(np.vstack((contrast, -contrast)), np.repeat([1, 0], len(contrast)))
    weights = {
        "version": 647,
        "keys": KEYS,
        "banks": SERIES,
        "positive": int(yes.sum()),
        "rows": len(x),
        "pairs": len(p),
        "center": center.tolist(),
        "scale": scale.tolist(),
        "vote": order.coef_[0].tolist(),
        "trees": [
            export(gate, x, gate.decision_function(x)),
            export(dichotomy, x, dichotomy.decision_function(x)),
            export(residual, x, residual.predict(x)),
        ],
    }
    with dest.open("x") as file:
        json.dump(weights, file, allow_nan=False, separators=(",", ":"))
    print(
        "Tomas, llegadas y contrastes de entrenamiento",
        len(x),
        yes.sum(),
        len(p),
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--destino", type=Path, default=WORK / "Pesos647.json")
    train(parser.parse_args().destino)

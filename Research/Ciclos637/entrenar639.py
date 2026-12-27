"""Entrenar solo en j636. Los contrastes de pares se calculan solo aquí."""

import argparse
import json
from pathlib import Path

import numpy as np
from entrenar_selector630 import export
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
)
from sklearn.linear_model import LogisticRegression

from banco637 import CAMERAS, WORK, cached, rows
from fusion639 import FIELDS, describe


def train_bank(bank):
    if bank not in tuple("j636" + k for k in CAMERAS):
        raise ValueError("Serie excluida del ajuste")
    with np.load(WORK / f"{bank}_638.npz", allow_pickle=False) as data:
        x, z, v, *_ = describe(*cached(bank), dict(data))
    obs = rows(bank)
    label = np.array([r["caso"] for r in obs])
    truth = np.array([r["verdad"] or 0.0 for r in obs])
    group = np.array([r["grupo"] for r in obs])
    first = np.flatnonzero(label == "llega")
    counter = np.flatnonzero(label == "mixta")
    if not np.array_equal(group[first], group[counter]):
        raise ValueError("Parejas no comparables")
    comparable = v[first] & v[counter]
    target = np.where(label == "mixta", 1, 0)
    return x[v], z[v], truth[v], target[v], x[first[comparable]], x[counter[comparable]]


def fit(path):
    series = ["j636" + k for k in CAMERAS]
    data = [train_bank(b) for b in series]
    x, z, y, mixta, p, n = [np.concatenate(a) for a in zip(*data, strict=True)]
    yes = y > 0
    # El reloj corrige errores en tramos cortos y largos sin saturar
    # a 8 s. La etiqueta de llegada informa solo la pérdida de entrenamiento.
    cfg = {
        "max_iter": 135,
        "learning_rate": 0.065,
        "max_leaf_nodes": 11,
        "min_samples_leaf": 40,
        "l2_regularization": 1.8,
        "early_stopping": False,
        "random_state": 639,
    }
    gate = HistGradientBoostingClassifier(**cfg).fit(x, yes)
    bias = HistGradientBoostingRegressor(loss="absolute_error", **cfg)
    bias.fit(x[yes], (y[yes] - z[yes]).clip(-0.75, 0.75))
    subset = yes | (mixta == 1)
    mix = HistGradientBoostingClassifier(**cfg).fit(x[subset], mixta[subset])
    # Ajustar un orden entre una llegada y una recuperación parcial de
    # igual historia inicial. En inferencia se puntúa solo una toma.
    both = np.vstack((p, n))
    med = np.median(both, axis=0)
    scale = np.std(both, axis=0).clip(1e-5, None)
    dx = ((p - med) / scale).clip(-4, 4) - ((n - med) / scale).clip(-4, 4)
    paired = LogisticRegression(C=0.015, fit_intercept=False, max_iter=400)
    paired.fit(np.vstack((dx, -dx)), np.repeat([1, 0], len(dx)))
    state = {
        "version": 639,
        "fields": FIELDS,
        "banks": series,
        "positive": int(yes.sum()),
        "rows": len(x),
        "pairs": len(dx),
        "med": med.tolist(),
        "scale": scale.tolist(),
        "vote": paired.coef_[0].tolist(),
        "trees": [
            export(gate, x, gate.decision_function(x)),
            export(bias, x, bias.predict(x)),
            export(mix, x, mix.decision_function(x)),
        ],
    }
    with path.open("x") as file:
        json.dump(state, file, separators=(",", ":"), allow_nan=False)
    print("Tomas, llegadas y pares", len(x), int(yes.sum()), len(dx))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--destino", type=Path, default=WORK / "Pesos639.json")
    fit(parser.parse_args().destino)

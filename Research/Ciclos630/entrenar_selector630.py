"""Ajuste local y exportación auditable. Solo usa 618, 619, 620 y 621."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from ajustar625 import read
from referencia625 import CHECK, FIT
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
)
from torch import nn

from selector630 import _inputs, _residual, _walk, design


def load():
    def rows(bank):
        a, f, y, _ = read(bank)
        _, _, valid = _inputs(a, f)
        with np.errstate(invalid="ignore"):
            x = design(a, f)
        d = x[:, 54]
        valid &= np.isfinite(x).all(1) & (d > 0) & (d <= 8.5)
        w = np.full(len(y), 0.5 if bank.startswith(("tono", "luz")) else 1.0)
        return x[valid], y[valid], w[valid]

    parts = [rows(k) for k in FIT + CHECK]
    return tuple(np.concatenate(v) for v in zip(*parts, strict=True))


def ensemble(x, y, w):
    opts = {
        "max_iter": 140,
        "learning_rate": 0.08,
        "max_leaf_nodes": 15,
        "min_samples_leaf": 45,
        "l2_regularization": 1,
        "early_stopping": False,
        "random_state": 234,
    }
    cls = HistGradientBoostingClassifier(**opts)
    clock = HistGradientBoostingRegressor(**opts, loss="absolute_error")
    has_time = y > 0
    cls.fit(x, has_time, sample_weight=w)
    delta = (y - x[:, 54]).clip(-0.5, 0.5)
    clock.fit(x[has_time], delta[has_time], sample_weight=w[has_time])
    return cls, clock


def export(model, x, target):
    # Las estructuras internas corresponden a scikit-learn 1.10. Solo se usan para
    # exportar. Se exige paridad numérica en todas las filas antes de escribir pesos.
    root, feat, left, right, cut = [], [], [], [], []
    depth = 0
    for row in model._predictors:
        (tree,) = row
        base = len(feat)
        root.append(base)
        for node in tree.nodes:
            depth = max(depth, int(node["depth"]))
            if node["is_leaf"]:
                left.append(len(feat))
                right.append(len(feat))
                feat.append(0)
                cut.append(float(node["value"]))
            else:
                left.append(base + int(node["left"]))
                right.append(base + int(node["right"]))
                feat.append(int(node["feature_idx"]))
                cut.append(float(node["num_threshold"]))
    baseline = float(model._baseline_prediction.item())
    copy = (baseline, depth, *map(np.array, (root, feat, left, right, cut)))
    for start in range(0, len(x), 512):
        block = slice(start, start + 512)
        np.testing.assert_allclose(
            _walk(x[block], copy), target[block], atol=1e-10, rtol=0
        )
    return {
        "base": baseline,
        "depth": depth,
        "root": root,
        "feat": feat,
        "l": left,
        "r": right,
        "cut": cut,
    }


def train_residual(seed, x, y, w):
    torch.manual_seed(seed)
    mu = np.median(x, axis=0)
    scale = (1.4826 * np.median(abs(x - mu), axis=0)).clip(min=1e-6)
    x_norm = torch.as_tensor(((x - mu) / scale).clip(-5, 5), dtype=torch.float32)
    delta = torch.as_tensor((y - x[:, 54]).clip(-0.5, 0.5), dtype=torch.float32)
    mass = torch.as_tensor(w, dtype=torch.float32)
    model = nn.Sequential(
        nn.Linear(x.shape[1], 48),
        nn.SiLU(),
        nn.Dropout(0.10),
        nn.Linear(48, 16),
        nn.SiLU(),
        nn.Dropout(0.10),
        nn.Linear(16, 1),
    )
    opt = torch.optim.AdamW(model.parameters(), lr=0.002)
    for _ in range(800):
        ids = torch.randint(len(x), (192,))
        residual = model(x_norm[ids])[:, 0] * 0.12 - delta[ids]
        loss = (torch.sqrt(residual.square() + 0.025**2) * mass[ids]).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    model.eval()
    arrays = [mu, scale, *(p.detach().numpy() for p in model.parameters())]
    pred = model(x_norm).detach().numpy()[:, 0] * 0.12
    np.testing.assert_allclose(pred, _residual(x, arrays), rtol=0, atol=1e-5)
    return [a.tolist() for a in arrays]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("salida", type=Path, help="Archivo JSON nuevo")
    args = cli.parse_args()
    if args.salida.exists():
        raise FileExistsError(args.salida)
    torch.set_num_threads(3)
    x, y, w = load()
    cls, timing = ensemble(x, y, w)
    valid = y > 0
    record = {
        "version": "630S",
        "columnas": x.shape[1],
        "series": FIT + CHECK,
        "ejemplos": len(x),
        "conTiempo": int(valid.sum()),
        "lectura": export(cls, x, cls.decision_function(x)),
        "sesgo": export(timing, x, timing.predict(x)),
        "redes": [
            train_residual(k, x[valid], y[valid], w[valid]) for k in (41, 29, 118, 211)
        ],
    }
    with args.salida.open("x") as file:
        file.write(json.dumps(record, separators=(",", ":"), allow_nan=False) + "\n")
    print("Tomas y llegadas", len(x), int(valid.sum()))


if __name__ == "__main__":
    main()

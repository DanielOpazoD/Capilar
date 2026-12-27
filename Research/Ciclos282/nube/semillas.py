"""Cuánto del error se corrige al promediar las dos inicializaciones de cada familia."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comprobar import HERE, read, sha
from estres import linear_forecast
from inferir282 import individuales


def decompose(e):
    """Identidad para errores de dos semillas emparejadas en la última dimensión."""
    if e.shape[-1] != 2 or not np.isfinite(e).all():
        raise ValueError("Se requieren dos errores finitos por observación.")
    e = e.reshape(-1, 2)
    mse = np.mean(e**2, axis=0)
    mean_error = np.mean(e.mean(1)**2)
    diversity = np.mean(((e[:, 0] - e[:, 1]) / 2)**2)
    np.testing.assert_allclose(mse.mean(), mean_error + diversity, atol=1e-12)
    return dict(n=len(e), seeds=mse.tolist(), ensemble=float(mean_error),
                reduction=float(diversity))


def evaluate(bank):
    digest = sha(bank)
    assert digest == read(HERE / "matrices.json")["input"]
    with np.load(bank, allow_pickle=False) as data:
        x, y = data["verifica_x"], data["verifica_label"].astype(float)
    z, curve, _ = individuales(x)
    truth = y[:, 6:44]
    pos = np.flatnonzero(y[:, 2] >= 0)
    neg = y[pos, 2].astype(int)
    distinct = np.maximum.accumulate((x[pos] != x[neg]).any(-1), axis=1)
    active = distinct & (abs(truth[neg] - truth[pos]) > 1e-5)
    band = (y[:, 5:6] > 0) & (truth >= 0.02) & (truth <= 0.20)
    event = y[:, 0] > 0
    slow = event & (y[:, 1] >= 6) & (y[:, 1] < 8)
    forecasts = [linear_forecast(z[:, i]) for i in range(8)]
    p, t = (np.stack(a, axis=1) for a in zip(*forecasts))
    errors = (curve[..., 0] - truth[:, None, :]).transpose(0, 2, 1)
    results = []
    for j in range(4):
        s = slice(2 * j, 2 * j + 2)
        r = errors[:, :, s]
        midpoint = (r[pos] + r[neg]) / 2
        half = (r[neg] - r[pos]) / 2
        results.append(dict(
            family=j,
            level=decompose(r[band]),
            common=decompose(midpoint[active]),
            differential=decompose(half[active]),
            brier=decompose(p[:, s] - y[:, 0:1]),
            hits=(abs(t[event, s] - y[event, 1:2]) < 0.5).sum(0).tolist(),
            slowHits=(abs(t[slow, s] - y[slow, 1:2]) < 0.5).sum(0).tolist(),
            alarms=(p[~event, s] > 0.90).sum(0).tolist(),
        ))
    return dict(
        source=sha(Path(__file__)),
        scores=sha(HERE / "Estres.json"),
        input=digest,
        results=results,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--banco", type=Path, required=True)
    torch.set_num_threads(1)
    print(json.dumps(evaluate(ap.parse_args().banco), indent=2, allow_nan=False))

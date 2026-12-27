"""Calibración lineal entre lectores. Una mano completa queda fuera en cada pliegue."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILE = HERE / "Fusion410.json"


def features(a, b, q, rival):
    # Las tres tareas no comparten coeficientes. Ningún dato de la escena como etiqueta entra aquí.
    x = [rival, q["progress"], q["info"], q["postVote"], q["support"]]
    for r in (a, b):
        x += [
            r[k]
            for k in (
                "event",
                "min",
                "ended",
                "endLow",
                "stop",
                "Pshort",
                "Plong",
                "stateLow",
                "at8",
                "p8",
                "near",
                "nearLate",
                "median",
                "before",
                "spread",
                "sd",
                "d8",
                "end",
                "double",
            )
        ]
    return np.asarray(x, dtype=float)


def fit(x, t):
    mean = x.mean(0)
    scale = x.std(0).clip(0.01)
    z = np.clip((x - mean) / scale, -4, 4)
    pos = t > 0

    def regression(label, mask, binary):
        u = np.column_stack((np.ones(mask.sum()), z[mask]))
        y = label[mask].astype(float)
        w = np.zeros(u.shape[1])
        lam = np.diag([0.0] + [0.014 * len(y)] * z.shape[1])
        for _ in range(14 if binary else 1):
            p = u @ w
            if binary:
                p = 1 / (1 + np.exp(-np.clip(p, -30, 30)))
            v = (p * (1 - p)) if binary else np.ones(len(p))
            w -= np.linalg.solve(u.T @ (u * v[:, None]) + lam, u.T @ (p - y) + lam @ w)
        return w.tolist()

    # El detector incluye las detenciones y los controles nulos.
    return {
        "mean": mean.tolist(),
        "scale": scale.tolist(),
        "weights": [
            regression(pos, t >= 0, True),
            regression(t >= 8, pos, True),
            regression(t, pos, False),
        ],
    }


def apply(model, x):
    w = np.asarray(model["weights"])
    z = np.clip((x - model["mean"]) / model["scale"], -4, 4)
    pred = z @ w[:, 1:].T + w[:, 0]
    pred[..., :2] = 1 / (1 + np.exp(-pred[..., :2].clip(-30, 30)))
    return pred


@lru_cache
def load():
    return json.loads(FILE.read_text())


def infer(a, b, q, rival):
    return apply(load(), features(a, b, q, rival)).tolist()


def training():
    from datos408 import W

    rows = [json.loads(line) for line in (W / "screen.jsonl").open()]
    assert len(rows) == 1920
    x = np.stack(
        [features(a["conjunto"], p, q, b) for _, _, _, _, _, _, p, q, a, b in rows]
    )
    t = np.asarray([r[0] or 0 for r in rows])
    seeds = np.asarray([r[4] for r in rows], int)
    assert len(set(seeds)) == 96
    # Distribuir por mano, cada una tiene ocho recuperaciones y cuatro controles nulos.
    order = np.random.default_rng(410).permutation(np.unique(seeds))
    preds = np.empty((len(t), 3))
    for test in np.array_split(order, 8):
        held = np.isin(seeds, test)
        preds[held] = apply(fit(x[~held], t[~held]), x[held])
    model = fit(x, t)
    FILE.write_text(json.dumps(model, allow_nan=False, indent=2) + "\n")
    np.save(W / "oof.npy", preds)
    for i in [0, 6, 7, 8, 9]:
        indices = (t >= i) & (t < i + 1)
        print(
            i,
            indices.sum(),
            np.round(np.quantile(preds[indices], [0.1, 0.5, 0.9], axis=0), 3),
        )


if __name__ == "__main__":
    training()

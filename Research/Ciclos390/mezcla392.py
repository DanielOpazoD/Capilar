"""Segundo experimento. Calibrar la mezcla de testigos en soporte completo."""

import json
from pathlib import Path

import numpy as np

from ajustar392 import paired
from estudio392 import order, summarize
from referencia392 import _INVERSE, _PROJECTION, _chroma

HERE = Path(__file__).resolve().parent


def observations(z):
    from luz378 import _references

    r = z["ref"].astype(float)
    prior = _chroma((r @ _INVERSE).clip(-20, 20)) @ _PROJECTION
    raw = 0.74 * z["g"].astype(float) + 0.26 * z["b"].astype(float) + prior[..., None]
    q = z["confidence"].astype(float)
    ext, shaft, alpha, mix = _references(r, q)
    a = alpha[..., None]
    discrepancy = np.linalg.norm(ext - shaft, axis=2, keepdims=True)
    # El producto se anula si falta uno de los dos testigos.
    delta = (ext - shaft) * 4 * a * (1 - a)
    predictors = np.concatenate(
        [mix, delta, delta / (1 + discrepancy / 3), mix * a, mix / (1 + q[..., 1:2])],
        axis=2,
    )
    return raw, prior[..., None], (mix @ _PROJECTION)[..., None], predictors


def fit():
    from perfiles366 import get

    xs, ys = [], []
    for tag in ("oldExamen", "oldReplica"):
        rows, z = get(tag)
        i, j = paired(rows, z)
        raw, _, mix, p = observations(z)
        y = raw - mix
        xs.append((p[i] - p[j]).reshape(-1, p.shape[-1]))
        ys.append((y[i] - y[j]).reshape(-1, 13))
    x = np.concatenate(xs)
    y = np.median(np.concatenate(ys), axis=1)
    # Una sola regresión compartida para las trece zonas.
    beta = np.zeros(x.shape[1])
    for _ in range(6):
        w = 1 / np.maximum(1.0, abs(y - x @ beta) / 1.5)
        beta = np.linalg.solve(
            x.T @ (x * w[:, None]) + np.eye(len(beta)) * len(x) * 0.25, x.T @ (y * w)
        )
    return beta.round(7)


def run(rows, z, beta):
    raw, prior, mix, predictors = observations(z)
    correction = (predictors @ beta)[..., None].clip(-3, 3)
    versions = {
        "prior342": raw - prior,
        "mix378": raw - mix,
        "adapt392": raw - mix - correction,
    }
    a, b = paired(rows, z)
    eligible = np.broadcast_to(z["valid"][:, None], raw.shape[:2])
    by_hand = []
    seeds = np.array([r["seed"] for r in rows])
    for seed in np.unique(seeds):
        take = seeds[a] == seed
        by_hand.append(
            [
                int(take.sum()),
                *[
                    float(np.abs(v[a[take]] - v[b[take]]).mean(axis=(1, 2)).sum())
                    for v in versions.values()
                ],
            ]
        )
    return {
        "support": summarize(versions, a, b, eligible),
        "order": order(rows, z, versions, eligible),
        "hand": by_hand,
    }


def aggregate(groups):
    rng = np.random.default_rng(392)
    total = np.zeros(4)
    simulated = np.zeros((10000, 4))
    for g in groups:
        v = np.array(g["hand"])
        total += v.sum(0)
        simulated += v[rng.integers(len(v), size=(len(simulated), len(v)))].sum(1)
    prior, mix, adapt = total[1:] / total[0]
    delta = (simulated[:, 3] - simulated[:, 2]) / simulated[:, 0]
    return {
        "prior342": prior,
        "mix378": mix,
        "adapt392": adapt,
        "difference": adapt - mix,
        "percent": 100 * (adapt / mix - 1.0),
        "interval95": np.percentile(delta, [2.5, 97.5]).tolist(),
    }


if __name__ == "__main__":
    import banco372
    from perfiles366 import get

    coef = fit()
    output = {"coef": coef.tolist()}
    for tag in ("examen", "replica"):
        output["366_" + tag] = run(*get(tag), coef)
        output["372_" + tag] = run(banco372.read(tag), banco372.profiles(tag), coef)
    output["aggregate"] = aggregate([v for k, v in output.items() if k != "coef"])
    print(output["aggregate"])
    (HERE / "Mezcla392.json").write_text(
        json.dumps(output, indent=2, allow_nan=False) + "\n"
    )

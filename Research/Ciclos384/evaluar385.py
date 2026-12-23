"""Evaluación retrospectiva de recuperación de color por mano separada."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np

from restaurar385 import TAIL, T, channels, fit, predict

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / "build/ciclos384/codec"
SEEDS = [s for i in range(20) for s in (29804001 + i, 29804081 + i)]
RATES = ("rgb", "crf17", "crf28")


def series(seed):
    with np.load(CACHE / f"{seed}.npz", allow_pickle=False) as z:
        assert (
            z["seed"] == seed
            and z["source"].item()
            == sha256((HERE / "captura385.py").read_bytes()).hexdigest()
        )
        p = z["patches"]
        assert p.shape == (2, 3, 39, 17, 17, 3)
        row = {
            "seed": seed,
            "fold": (seed - 1) % 4,
            "target": float(z["target"]),
            "limit": float(z["stop"]),
            "changed": dict(zip(RATES, z["changed"].tolist(), strict=True)),
            "hashes": {name: z[name].T.tolist() for name in ("encoded", "decoded")},
        }
        return row, p


def score(v, target):
    delta = (v[1] - v[0])[TAIL]
    truth = (target[1] - target[0])[TAIL]
    return {
        "mae": float(abs(v - target).mean()),
        "tail": float(abs(v - target)[:, TAIL].mean()),
        "gapError": float(abs(delta - truth).mean()),
        "gap": float(delta.mean()),
        "at9": float(np.mean(abs(v - target)[:, T == 9])),
    }


def run():
    rows, data = zip(*(series(s) for s in SEEDS), strict=True)
    z = np.asarray(data)
    target = np.asarray([[channels(v)[0] for v in u] for u in z[:, :, 0]])
    for r, ref in zip(rows, target, strict=True):
        r["rgb"] = score(ref, ref)
    folds = np.asarray([r["fold"] for r in rows])
    models = {}
    for k, name in enumerate(RATES[1:], 1):
        raw = z[:, :, k]
        x = np.empty((len(rows), 2, 38, 13))
        base = np.empty_like(target)
        for i, obs in enumerate(raw):
            for j, u in enumerate(obs):
                base[i, j], x[i, j] = channels(u)
        for f in range(4):
            train, test = folds != f, folds == f
            assert train.sum() == 30 and test.sum() == 10
            params = fit(x[train], (target - base)[train])
            models[f"{name}.{f}"] = params
            for i in np.where(test)[0]:
                adj = np.stack([predict(obs, params) for obs in raw[i]])
                r = rows[i]
                r[name] = {
                    "direct": score(base[i], target[i]),
                    "adjusted": score(adj, target[i]),
                }
                if r["changed"][name] == 0:
                    assert np.array_equal(raw[i, 0], raw[i, 1]) and np.array_equal(
                        adj[0], adj[1]
                    )
    return {"rows": rows, "models": models}


def summarize(data):
    rows = data["rows"]
    rng = np.random.default_rng(385)
    # Preservar las dos ramas de cada mano y la cantidad a cada lado de 8 s.
    idx = np.hstack(
        [
            rng.choice(
                [i for i, r in enumerate(rows) if (r["target"] >= 8) == late],
                (10000, 20),
            )
            for late in (False, True)
        ]
    )

    def agg(a):
        return [
            float(a.mean()),
            *np.quantile(a[idx].mean(axis=1), [0.025, 0.975]).tolist(),
        ]

    summary = {
        "pairs": len(rows),
        "rgbGap": float(np.mean([r["rgb"]["gap"] for r in rows])),
    }
    for rate in RATES[1:]:
        rateIndex = RATES.index(rate)
        identical = [
            r["seed"] for r in rows if len(set(r["hashes"]["encoded"][rateIndex])) == 1
        ]
        decoded = [
            r["seed"] for r in rows if len(set(r["hashes"]["decoded"][rateIndex])) == 1
        ]
        result = {
            "identical": identical,
            "samePixels": decoded,
            "changedMedian": float(np.median([r["changed"][rate] for r in rows])),
        }
        for metric in rows[0]["rgb"]:
            u, w = [
                np.array([r[rate][k][metric] for r in rows])
                for k in ("direct", "adjusted")
            ]
            result[metric] = {
                "direct": float(u.mean()),
                "adjusted": float(w.mean()),
                "difference": agg(w - u),
                "reduced": int(sum(w < u)),
            }
        for kind in ("direct", "adjusted"):
            v = np.asarray([r[rate][kind]["gap"] for r in rows])
            result[kind] = {
                "positive": int((v > 0).sum()),
                "negative": int((v < 0).sum()),
                "zero": int((v == 0).sum()),
            }
        summary[rate] = result
    return summary


if __name__ == "__main__":
    data = run()
    data["summary"] = summarize(data)
    print(json.dumps(data["summary"], indent=2))
    (HERE / "Restauracion385.json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n"
    )

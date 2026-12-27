"""Pruebas sin datos por defecto. --diagnostico abre exclusivamente 412."""

import csv
import json
import sys
import unittest
from hashlib import sha256
from pathlib import Path

import numpy as np

import perdida417 as model


class Test417(unittest.TestCase):
    def test_profile(self):
        x = np.random.default_rng(417).normal(size=(5, 38, 124)).astype("f")
        baseline = x.copy()
        expected = model.score(x)
        self.assertTrue(np.all((expected >= 0) & (expected <= 1)))
        np.testing.assert_array_equal(x, baseline)
        np.testing.assert_allclose(model.score(x[2:3]), expected[2:3], atol=1e-10)
        np.testing.assert_allclose(model.score(x[::-1]), expected[::-1], atol=1e-10)
        self.assertEqual(model.score(x[:0]).shape, (0,))
        np.testing.assert_array_equal(model.score(np.zeros_like(x)), np.ones(len(x)))
        x[:, :, :36] = 100
        x[:, :, 93:] = 100
        np.testing.assert_array_equal(model.score(x), expected)

    def test_invalid(self):
        for x in [
            np.ones((38, 124)),
            np.ones((1, 37, 124)),
            np.full((1, 38, 124), np.nan),
        ]:
            with self.assertRaises(ValueError):
                model.score(x)

    def test_contrast(self):
        rows = [
            {
                "feed": "a",
                "crf": i,
                "case": "llega",
                "seed": 3,
                "raw": "b",
                "family": "hill",
            }
            for i in (28, 18)
        ]
        i, j = model.opposites(rows, [0, 1], [0, 1])
        np.testing.assert_array_equal([i, j], [[1], [0]])
        self.assertEqual(model.opposites(rows, [0, 0], [0, 1]).shape, (2, 0))
        with self.assertRaises(ValueError):
            model.opposites(rows, [0, 1], [0])


def auc(y, s):
    p, q = s[y == 1], s[y == 0]
    if not len(p) or not len(q):
        return None
    return float(np.mean((p[:, None] > q) + 0.5 * (p[:, None] == q)))


def diagnostic():
    import banco412
    from datos402 import expand, observations
    from metricas412 import mark

    path = model.HERE.parent / "Ciclos408"
    rows = banco412.read()
    blocks = []
    for tag in banco412.GROUPS:
        z = banco412.profiles(tag)
        blocks.append(expand(observations(z, banco412.inputs(tag)), z))
    x = np.concatenate(blocks)
    scores = model.score(x)
    with (path / "Evaluacion412.csv").open() as f:
        rr = {r["key"]: r for r in csv.DictReader(f)}
    assert len(scores) == len(rr) == len(rows) == 960
    assert all(rr[r["key"]]["sha"] == r["sha"] for r in rows)
    stats = [mark(rr[r["key"]], "final") for r in rows]
    y = model.targets(rows, path / "Pixeles412b.json")
    seeds = np.array([r["seed"] for r in rows])
    ids = np.flatnonzero(y >= 0)
    i, j = model.opposites(rows, y, ids)
    positive, negative = y == 1, y == 0
    a = np.array([r["case"] == "llega" for r in rows])
    b = np.array([r["case"] == "detenida" for r in rows])
    fp = np.array([s.get("fp", 0) for s in stats])
    t = np.array([r["T"] or 0 for r in rows])

    def describe(mask):
        s = scores[mask]
        losses = positive & mask
        m = [v for v, ok in zip(stats, mask, strict=True) if ok]
        errors = [v["error"] for v in m if v.get("valid")]
        return dict(
            n=len(s),
            mean=float(s.mean()) if len(s) else None,
            stalls=int(sum(b & mask)),
            arrivals=int(sum(a & mask)),
            lossExamples=int(sum(losses)),
            points=len(errors),
            MAE=float(np.mean(errors)) if errors else None,
            **{
                k: sum(v.get(k, 0) for v in m)
                for k in ("fp", "controlFP", "early", "joint", "over", "under", "large")
            },
        )

    strata = {
        "all": np.ones(len(y), bool),
        "identical": positive,
        "different": negative,
        "null": y < 0,
        "FP": fp == 1,
        "stalls": b,
        "arrivals": a,
        "slow": (t >= 7) & (t <= 8.5),
    }
    high = scores >= 0.5
    for name in ("all", "slow", "stalls", "arrivals", "null"):
        mask = strata[name]
        strata[name + "High"] = mask & high
        strata[name + "Low"] = mask & ~high

    arrivals = np.flatnonzero(a)
    index = {r["key"]: k for k, r in enumerate(rows)}
    controls = np.array([index[rows[k]["sibling"]] for k in arrivals])
    assert np.array_equal(y[arrivals], y[controls])
    assert len(np.unique(seeds)) == 48
    crf = np.array([r["crf"] for r in rows])
    # Intervalo por remuestreo de manos, conservando cada gemelo y recodificación.
    rng = np.random.default_rng(417)
    clone = np.stack([np.flatnonzero(seeds == u) for u in sorted(np.unique(seeds))])
    boots = []
    for _ in range(1000):
        ix = clone[rng.integers(0, len(clone), len(clone))].ravel()
        ix = ix[a[ix]]
        boots.append(auc(y[ix], scores[ix]))
    with np.load(model.WEIGHTS, allow_pickle=False) as p:
        sizes = {
            k: int(p[k])
            for k in (
                "trainSize",
                "calibrationSize",
                "paired",
                "positives",
                "calibrationPositives",
            )
        }
        assert not set(p["calibrationSeeds"]) & set(seeds)
        assert seeds.min() >= 30801001
        base = float(p["calibrationPositives"] / p["calibrationSize"])
    desc = {
        "source": sha256(Path(model.__file__).read_bytes()).hexdigest(),
        "weights": sha256(model.WEIGHTS.read_bytes()).hexdigest(),
        "training": sizes,
        "hands": len(clone),
        "pairs": len(arrivals),
        "identicalPairs": int(sum(positive & a)),
        "pairedComparisons": len(i),
        "ordered": int(sum(scores[i] > scores[j])),
        "aucArrival": auc(y[a], scores[a]),
        "bootstrap95": np.quantile(boots, [0.025, 0.975]).tolist(),
        "aucStall": auc(y[b], scores[b]),
        "aucByCRF": {
            str(c): auc(y[a & (crf == c)], scores[a & (crf == c)]) for c in (18, 28)
        },
        "aucFPOnStalls": auc(fp[b], scores[b]),
        "brier": float(np.mean((y[ids] - scores[ids]) ** 2)),
        "brierConstant": float(np.mean((y[ids] - base) ** 2)),
        "highOnLoss": int(sum(high & positive)),
        "highOnDifferent": int(sum(high & negative)),
        "strata": {k: describe(mask) for k, mask in strata.items()},
    }
    (model.HERE / "Perdida417.json").write_text(
        json.dumps(desc, indent=2, allow_nan=False) + "\n"
    )
    print({k: v for k, v in desc.items() if k != "strata"})
    for k in (
        "all",
        "allHigh",
        "allLow",
        "stallsHigh",
        "slow",
        "slowHigh",
        "FP",
        "null",
    ):
        print(k, desc["strata"][k])


if __name__ == "__main__":
    if sys.argv[1:] == ["--diagnostico"]:
        diagnostic()
    else:
        unittest.main()

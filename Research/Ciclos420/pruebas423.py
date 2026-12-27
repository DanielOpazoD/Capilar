"""Pruebas de 423. La opción --diagnostico usa solo la evaluación abierta de 418."""

import json
import sys
import unittest
from hashlib import sha256
from pathlib import Path

import numpy as np

import compartido423 as model


class Tests(unittest.TestCase):
    def test_score(self):
        x = np.random.default_rng(423).normal(size=(4, 38, 124))
        s = model.score(x)
        self.assertTrue(np.all((s >= 0) & (s <= 1)))
        np.testing.assert_allclose(model.score(x[1:2]), s[1:2], atol=1e-10)
        np.testing.assert_allclose(model.score(x[::-1]), s[::-1], atol=1e-10)
        self.assertEqual(model.score(x[:0]).shape, (0,))
        np.testing.assert_array_equal(model.score(np.zeros_like(x)), np.zeros(4))
        x[:, :, :36] = 10
        x[:, :, 108:] = 0
        np.testing.assert_allclose(model.score(x), s, atol=1e-10)

    def test_invalid(self):
        for x in [
            np.ones((38, 124)),
            np.ones((1, 37, 124)),
            np.full((1, 38, 124), np.nan),
        ]:
            with self.assertRaises(ValueError):
                model.score(x)

    def test_pair(self):
        rows = [
            {
                "seed": k,
                "family": "hill",
                "light": "a",
                "motion": 0,
                "crf": 18,
                "case": c,
            }
            for k, c in ((1, "llega"), (2, "detenida"), (1, "detenida"), (2, "llega"))
        ]
        i, j = model.mates(rows)
        np.testing.assert_array_equal(i, [0, 3])
        np.testing.assert_array_equal(j, [2, 1])


def diagnostic():
    import banco418
    from datos402 import expand, observations
    from metricas418 import mark

    x = []
    for tag in banco418.GROUPS:
        z = banco418.profiles(tag)
        x.append(expand(observations(z, banco418.inputs(tag)), z))
    x = np.concatenate(x)
    rows = model.read(418)
    assert len(rows) == len(x) == 960
    assert all(
        r["key"] == s["key"] and r["sha"] == s["sha"]
        for r, s in zip(rows, banco418.read(), strict=True)
    )
    scores = model.score(x)
    seed = np.array([int(r["seed"]) for r in rows])
    with np.load(model.FILE) as w:
        assert not set(seed) & set(w["hands"])
        training = {k: w[k].item() for k in w.files if w[k].ndim == 0}
    stats = [mark(r, "final") for r in rows]

    def indicator(k):
        return np.array([bool(v.get(k)) for v in stats])

    def values(k):
        return np.array([float(r[k] or 0) for r in rows])

    t = values("T")
    a = t > 0
    stop = np.array([r["case"] == "detenida" for r in rows])
    i, j = model.mates(rows)
    assert len(i) == 384
    previous = values("rival")
    event = values("conjunto_event")
    spread = values("conjunto_spread")
    answered = np.array([bool(r["final_side"]) for r in rows])
    low = spread <= 0.40
    fp = indicator("fp")
    useful = indicator("useful")
    valid = indicator("valid")

    def group(mask):
        s = scores[mask]
        return {
            "n": int(mask.sum()),
            "hands": len(set(seed[mask])),
            "FP": int(sum(mask & fp)),
            "points": int(sum(mask & valid)),
            "useful": int(sum(mask & useful)),
            "joint": int(sum(mask & indicator("joint"))),
            "scoreQ": np.percentile(s, [0, 25, 50, 75, 100]).tolist() if len(s) else [],
            "meanEvent418": float(event[mask].mean()) if len(s) else None,
            "meanRival411": float(previous[mask].mean()) if len(s) else None,
        }

    def compare(p):
        d = p[i] - p[j]
        diff = p[a][:, None] - p[stop][None, :]
        return {
            "brier": float(np.mean((p - a) ** 2)),
            "brierNoNull": float(np.mean((p[a | stop] - a[a | stop]) ** 2)),
            "paired": float(np.mean((d > 0) + 0.5 * (d == 0))),
            "aucOnStalls": float(np.mean((diff > 0) + 0.5 * (diff == 0))),
            "nullGe50": int(sum((~a) & (~stop) & (p >= 0.5))),
        }

    summary = {
        "all": group(np.ones(len(x), bool)),
        "FP": group(fp),
        "FP_low": group(fp & low),
        "useful": group(useful),
        "useful_slow": group(useful & (t >= 6) & (t < 8)),
        "low_and_accepted": group(low & answered),
        "stalls": group(stop),
        "arrivals": group(a),
        "shared": group(fp & low & (previous >= 0.5) & (event >= 0.5)),
        "abstainHigh": group((~answered) & (scores >= 0.8)),
        "abstainHighTrue": group((~answered) & (scores >= 0.8) & a),
    }
    entries = []
    for k in np.flatnonzero(fp):
        r = rows[k]
        entries.append(
            {
                "key": r["key"],
                "seed": int(seed[k]),
                "decision": r["decision"],
                "event": float(event[k]),
                "spread": float(spread[k]),
                "rival": float(previous[k]),
                "score": float(scores[k]),
                "twin": float(scores[i[j == k][0]]) if stop[k] else None,
            }
        )
    report = {
        "source": sha256(Path(model.__file__).read_bytes()).hexdigest(),
        "weights": sha256(model.FILE.read_bytes()).hexdigest(),
        "training": training,
        "comparison": {
            "423": compare(scores),
            "411": compare(previous),
            "418": compare(event),
        },
        "strata": summary,
        "vetoed": {
            str(cut): group(answered & (scores < cut))
            for cut in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
        },
        "errors": entries,
    }
    (model.HERE / "Compartido423.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    print(report["comparison"])
    for k, v in summary.items():
        print(k, v["n"], v["FP"], v["useful"], np.round(v["scoreQ"], 3))
    for k, v in report["vetoed"].items():
        print("Retirados", k, v["FP"], v["useful"], v["points"])
    for r in entries:
        print(
            r["seed"],
            *(round(r[k], 3) for k in ("spread", "event", "rival", "score", "twin")),
        )


if __name__ == "__main__":
    if sys.argv[1:] == ["--diagnostico"]:
        diagnostic()
    else:
        unittest.main()

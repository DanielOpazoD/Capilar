"""Pruebas analíticas y auditoría descriptiva de desarrollo de 498."""

from math import exp, log
import json
from pathlib import Path
from statistics import mean
import sys
import unittest

from residual498 import _summary, predict


def exponential(t, plateau=0):
    k = log(10) / t
    gain = exp(0.5 * k)
    curve = [max(plateau * gain, exp(-k * i / 2)) for i in range(19)]
    # Fijar el contraste de corrección nula para aislar el eje temporal.
    a = 19 + 13 * 0.003 / 0.014
    return dict(
        valid=1,
        tracked=True,
        local=dict(
            curve=curve, gain=gain, amplitude=a / gain, coverage=1.0, uncertainty=0.01
        ),
        opt=0,
        stability=dict(crossing=t, agreement=1.0),
        occlusion=dict(observed=curve.copy(), observed8=curve[15] / gain),
    )


class PruebasResidual(unittest.TestCase):
    def test_traslado(self):
        for k in (0.17, 0.26, 0.32):
            y = [exp(-k * (4.5 + i / 2)) for i in range(11)]
            for d in _summary(y, k)[:3]:
                self.assertAlmostEqual(d, exp(-k * 8), places=12)

    def test_tiempos(self):
        for t, side in ((7.2, -1), (7.8, None), (8, 1), (8.2, 1), (8.5, 1)):
            p = predict(exponential(t))
            self.assertEqual(p["side"], side)
            self.assertLess(abs(p["estimate"] - t), 0.2)
            self.assertEqual(p["time"] is not None, side == -1)

    def test_controles(self):
        for plateau in (1.0, 0.11, 0.105, 0.101):
            self.assertIsNone(predict(exponential(8.2, plateau))["side"])

    def test_desacuerdo(self):
        r = exponential(8.4)
        r["occlusion"] = exponential(6.5)["occlusion"]
        self.assertIsNone(predict(r)["side"])

    def test_faltantes(self):
        r = exponential(8.4)
        for q in (
            {},
            dict(r, tracked=False),
            dict(r, valid=False),
            dict(r, opt=0.9),
            dict(r, occlusion={}),
            dict(r, stability={}),
        ):
            self.assertIsNone(predict(q)["side"])
        for bad in (None, float("nan"), float("inf")):
            r["local"]["curve"][15] = bad
            self.assertIsNone(predict(r)["side"])
            json.dumps(predict(r), allow_nan=False)

    def test_sin_etiquetas(self):
        r = exponential(8.4)
        self.assertEqual(
            predict(r),
            predict(
                dict(
                    r, seed=99, T=None, case="control", risk=None, crf=28, family="otra"
                )
            ),
        )


def auc(rows, field):
    high = [s[field] for r, s in rows if r["T"] >= 8]
    low = [s[field] for r, s in rows if r["T"] < 8]
    return round(mean((x > y) + 0.5 * (x == y) for x in high for y in low), 4)


def audit(n):
    from politica490 import follows

    path = (
        Path(__file__).resolve().parent.parent
        / f"Ciclos{n - 4}"
        / f"Evaluacion{n}.jsonl"
    )
    data = []
    with path.open() as f:
        for line in f:
            r = json.loads(line)
            if n == 490:
                r["tracked"] = follows(r)
            s = predict(r)
            assert s == predict(
                {
                    k: r[k]
                    for k in (
                        "tracked",
                        "valid",
                        "local",
                        "occlusion",
                        "stability",
                        "opt",
                    )
                }
            )
            json.dumps(s, allow_nan=False)
            data.append((r, s))
    print(n, len(data), len({r["seed"] for r, s in data}), "semillas")
    near = [
        (r, s) for r, s in data if 7.5 <= (r["T"] or 0) <= 8.5 and s["late"] is not None
    ]
    for subset in (near, [(r, s) for r, s in near if r["opt"] <= 0.45]):
        print(
            "AUC en",
            len(subset),
            {k: auc(subset, k) for k in ("raw", "before", "after", "deficit", "late")},
        )
    for gate in [False, True] if n == 496 else [False]:

        def side(r, s):
            return s["side"] if not gate or r["risk"]["event"] >= 0.85 else None

        print("Filtro de recuperación", gate)
        for lo, hi in ((0, 0), (0.1, 7.49999), (7.5, 7.99999), (8, 8.5), (8.50001, 99)):
            subset = [(r, s) for r, s in data if lo <= (r["T"] or 0) <= hi]
            late = [r for r, s in subset if side(r, s) == 1]
            print(
                lo,
                hi,
                len(subset),
                "tempranos",
                sum(side(r, s) == -1 for r, s in subset),
                "tardíos",
                len(late),
                "semillas",
                len({r["seed"] for r in late}),
                "CRF",
                [sum(r["crf"] == c for r in late) for c in (0, 18, 28)],
                "previo sin/temprano/tardío",
                [
                    sum((r.get(str(n)) or {}).get("side") == k for r in late)
                    for k in (None, -1, 1)
                ],
            )


if __name__ == "__main__":
    if "--medir" in sys.argv:
        for n in (490, 496):
            audit(n)
    else:
        unittest.main()

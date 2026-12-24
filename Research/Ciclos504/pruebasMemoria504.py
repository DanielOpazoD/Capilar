"""Ensayos ópticos independientes y auditoría retrospectiva de 504."""

from math import exp, log
import json
import sys
import unittest
from pathlib import Path
from statistics import mean
from memoria504 import predict, fit, END


def test_curve(t=8.3, stop=0):
    k = log(10) / t
    gain = exp(0.5 * k)
    curve = [max(gain * stop, exp(-k * i / 2)) for i in range(19)]
    return dict(
        valid=1,
        tracked=True,
        opt=0.92,
        local=dict(
            first=0,
            curve=curve,
            prior=curve.copy(),
            holdout=0.005,
            gain=gain,
            uncertainty=0.008,
        ),
        occlusion=dict(observed=curve.copy(), observed8=curve[15] / gain),
        stability=dict(crossing=t, agreement=0.95),
    )


class Analiticas(unittest.TestCase):
    def test_pivotes(self):
        y = {i: 0.018 + 0.08 * exp(0.24 * (8 - 0.5 * (i + 1))) for i in range(19)}
        for skip in [None, 15, 17, 18]:
            d, e = fit(y, 11, 18, skip)
            self.assertAlmostEqual(d, 0.098)
            self.assertAlmostEqual(e, 0.018 + 0.08 * END)

    def test_ideal(self):
        for t in (7.2, 7.4, 8.2, 8.3, 8.5):
            s = predict(test_curve(t))
            self.assertEqual(s["side"], 1 if t >= 8 else -1)
            self.assertLess(abs(s["time"] - t), 0.10)

    def test_transitorio(self):
        for stop in (0.105, 0.11, 0.14):
            for i in (14, 16, 17, 18):
                r = test_curve(stop=stop)
                r["local"]["curve"][i] = r["occlusion"]["observed"][i] = 0.05
                self.assertFalse(predict(r)["supported"])

    def test_rebote(self):
        r = test_curve()
        r["local"]["curve"][-1] = r["occlusion"]["observed"][-1] = 0.17
        self.assertFalse(predict(r)["supported"])

    def test_repetido(self):
        r = test_curve()
        for c in (r["local"]["curve"], r["occlusion"]["observed"]):
            c[11:15] = [c[11]] * 4
            c[15:] = [c[-1]] * 4
        s = predict(r)
        self.assertFalse(s["supported"])
        self.assertGreaterEqual(s["repeated"], 4)

    def test_iluminacion(self):
        r = test_curve()
        for i in range(7, 17, 2):
            r["local"]["curve"][i] += 0.03
        s = predict(r)
        self.assertGreater(s["lightWeight"], 0)
        self.assertLess(abs(s["time"] - 8.3), 0.25)

    def test_vacios(self):
        r = test_curve()
        for q in ({}, dict(r, tracked=False), dict(r, valid=0), dict(r, occlusion={})):
            self.assertFalse(predict(q)["supported"])
        for val in (None, float("nan"), float("inf")):
            r["local"]["curve"][-1] = val
            s = predict(r)
            self.assertFalse(s["supported"])
            json.dumps(s, allow_nan=False)

    def test_metadatos(self):
        r = test_curve()
        self.assertEqual(
            predict(r),
            predict(dict(r, neural={}, T=None, crf=28, case="nula", seed=1234)),
        )


def auc(sub):
    # Diferenciar la recuperación de una detención con igual disponibilidad.
    values = [
        (r["case"], s["event"], r["local"]["event"])
        for r, s in sub
        if r["case"] in ("llega", "detenida")
        and s["event"] is not None
        and r["local"]["event"] is not None
    ]
    scores = []
    for i in (2, 1):
        a = [v[i] for v in values if v[0] == "llega"]
        b = [v[i] for v in values if v[0] == "detenida"]
        scores.append(
            round(mean((x > y) + 0.5 * (x == y) for x in a for y in b), 3)
            if a and b
            else None
        )
    return [len(values), *scores]


def audit(n):
    from politica490 import follows

    path = (
        Path(__file__).resolve().parent.parent
        / f"Ciclos{n - 4}"
        / f"Evaluacion{n}.jsonl"
    )
    rows = []
    with path.open() as f:
        for line in f:
            r = json.loads(line)
            if n == 490:
                r["tracked"] = follows(r)
            s = predict(
                {
                    k: r[k]
                    for k in (
                        "valid",
                        "tracked",
                        "opt",
                        "local",
                        "occlusion",
                        "stability",
                    )
                }
            )
            assert s == predict(r)
            json.dumps(s, allow_nan=False)
            rows.append((r, s))
    print(n, len(rows), len({r["seed"] for r, s in rows}), "semillas")
    for lim in [0] if n == 490 else [0, 0.8]:
        subset = [
            (r, s)
            for r, s in rows
            if s["supported"] and (not lim or r["risk"]["event"] >= lim)
        ]
        late = [r for r, s in subset if s["side"] == 1]
        target = [r for r in late if 8 <= (r["T"] or 0) <= 8.5]
        print(
            "Filtro",
            lim,
            "votos",
            len(subset),
            "controles",
            sum(r["T"] is None for r, s in subset),
            "de",
            sum(r["T"] is None for r, s in rows),
            "tardíos sobre <8",
            sum(0 < (r["T"] or 0) < 8 for r in late),
            "de",
            sum(0 < (r["T"] or 0) < 8 for r, s in rows),
            "objetivo",
            len(target),
            "de",
            sum(8 <= (r["T"] or 0) <= 8.5 for r, s in rows),
            "previo sin/temprano/tardío",
            [
                sum((r[str(n)] or {}).get("side") == k for r in target)
                for k in (None, -1, 1)
            ],
        )
    for name, sub in [
        ("todos", rows),
        ("descenso", [(r, s) for r, s in rows if r["light"] == "descenso"]),
    ] + [(str(c), [(r, s) for r, s in rows if r["crf"] == c]) for c in (0, 18, 28)]:
        positive = [(r, s) for r, s in sub if r["T"]]
        timed = [(r, s) for r, s in positive if s["supported"]]
        print(
            name,
            "N/AUC local y temporal",
            auc(sub),
            "llegadas",
            len(positive),
            "índice",
            sum(s["event"] is not None for r, s in positive),
            "votos",
            len(timed),
            "mezcla luz",
            sum(bool(s["lightWeight"]) for r, s in positive),
            "MAE",
            round(mean(abs(r["T"] - s["time"]) for r, s in timed), 3)
            if timed
            else None,
        )


if __name__ == "__main__":
    if "--medir" in sys.argv:
        for n in (490, 496, 502):
            audit(n)
    else:
        unittest.main()

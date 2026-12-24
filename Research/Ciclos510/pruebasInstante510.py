"""Regresión de los prefijos y análisis opcional de los tres históricos."""

import json
import unittest
from copy import deepcopy
from math import exp, log
from pathlib import Path

import numpy as np
from instante510 import predict, PREFIX


def example(t=8.3, f=0, stop=0.0):
    # Una latencia de 0,2 s permite probar interpolación entre formas del banco.
    v = [max(stop, exp(-log(10) * (i / 2 - 0.2) / (t - 0.2))) for i in range(1, 20)]
    x = [value / v[f] if i >= f else None for i, value in enumerate(v)]
    return dict(
        valid=1,
        tracked=True,
        opt=0.0,
        local=dict(first=f, amplitude=21 * v[f], curve=x),
        occlusion=dict(observed=x.copy()),
    )


class Instant(unittest.TestCase):
    def test_continuas(self):
        for t in [3, 5, 7.5, 8.3]:
            q = predict(example(t))
            self.assertTrue(q["confirmed"])
            self.assertLess(abs(q["time"] - t), 0.2)
            self.assertEqual(q["late"] >= 0.5, t >= 8)
            self.assertEqual(q["time"], q["curve"][-1]["time"])
            self.assertEqual([p["at"] for p in q["curve"]], [n / 2 for n in PREFIX])
            self.assertEqual(q["support"], 3)

    def test_separar_llegada_de_tiempo(self):
        complete = predict(example(8.3))
        for stop in [0.105, 0.110]:
            q = predict(example(8.3, stop=stop))
            # La detención al 89,5 % aún comparte el primer tramo.
            if stop == 0.105:
                self.assertEqual(complete["curve"], q["curve"])
            self.assertLess(q["event"], complete["event"])
            self.assertFalse(q["confirmed"])

    def test_cada_prefijo_se_conserva(self):
        q = predict(example())
        for n in PREFIX:
            r = example()
            for k, z in (("local", "curve"), ("occlusion", "observed")):
                r[k][z][n:] = [0.35] * (19 - n)
            r["local"].update(gain=0.8, forecast=1.0, late=0.0, end=0.55)
            r["occlusion"].update(observed8=0.0, end=0.5)
            r.update(stability=dict(crossing=2), opt=1.0)
            altered = predict(r)
            original = [p for p in q["curve"] if p["at"] <= n / 2]
            self.assertEqual(
                [p for p in altered["curve"] if p["at"] <= n / 2], original
            )
            self.assertFalse(altered["confirmed"])

    def test_prefijo_sin_cola(self):
        r = example(f=3)
        q = predict(r)
        for key in ("local", "occlusion"):
            k = "curve" if key == "local" else "observed"
            r[key][k][11:] = [None] * 8
        short = predict(r)
        self.assertEqual(short["curve"], q["curve"][:1])
        self.assertIsNone(short["time"])
        self.assertFalse(short["confirmed"])

    def test_cancela_factor_comun(self):
        for f in [1, 2, 3]:
            r = example(f=f)
            q = predict(r)
            r["local"]["curve"] = [
                v * 0.5 if v is not None else None for v in r["local"]["curve"]
            ]
            self.assertEqual(predict(r), q)

    def test_soporte_parcial(self):
        r = example()
        r["local"]["curve"][16] = None
        q = predict(r)
        self.assertEqual(q["support"], 2)
        self.assertTrue(q["confirmed"])
        r["local"]["curve"][18] = None
        missing = predict(r)
        self.assertFalse(missing["confirmed"])
        self.assertEqual(missing["curve"], q["curve"])

    def test_rechazo(self):
        r = example()
        for x in [
            None,
            {},
            dict(r, valid=False),
            dict(r, tracked=False),
            dict(r, local=5),
            dict(r, local=dict(r["local"], curve=[])),
            dict(r, local=dict(r["local"], first=-1)),
            dict(r, local=dict(r["local"], amplitude=float("nan"))),
        ]:
            q = predict(x)
            self.assertFalse(q["confirmed"])
            self.assertIsNone(q["time"])
            json.dumps(q, allow_nan=False)

    def test_identidad(self):
        r = example()
        backup = deepcopy(r)
        q = predict(r)
        self.assertEqual(backup, r)
        foreign = dict(
            r,
            T=10,
            case="detenida",
            family="hill",
            crf=18,
            seed=12,
            limit=0.89,
            **{"496": dict(side=1)},
        )
        self.assertEqual(q, predict(foreign))
        json.dumps(q, allow_nan=False)


def audit():
    """Solo históricos. Separar las etiquetas de la inferencia."""
    rows = []
    root = Path(__file__).resolve().parent.parent
    for k in [496, 502, 508]:
        with (root / f"Ciclos{k - 4}" / f"Evaluacion{k}.jsonl").open() as fh:
            for r in map(json.loads, fh):
                q = predict(
                    {
                        key: r[key]
                        for key in ["valid", "tracked", "local", "occlusion", "opt"]
                    }
                )
                rows.append((k, r, q))
    assert len(rows) == 1872
    for title, sub in [
        (str(k), [row for row in rows if row[0] == k]) for k in (496, 502, 508)
    ] + [("todos", rows), ("abstenciones", [row for row in rows if not row[1]["496"]])]:
        active = [(r, q) for _, r, q in sub if 7 <= (r["T"] or 0) <= 8.5]
        valid = [(r, q) for r, q in active if q["time"] is not None]
        ok = [(r, q) for r, q in valid if q["confirmed"]]

        def mae(data):
            return np.mean([abs(q["time"] - r["T"]) for r, q in data])

        def auc(data):
            low = [q["late"] for r, q in data if r["T"] < 8]
            high = [q["late"] for r, q in data if r["T"] >= 8]
            d = np.subtract.outer(high, low)
            return np.mean((d > 0) + 0.5 * (d == 0))

        controls = sum(q["confirmed"] and not r["T"] for _, r, q in sub)
        print(
            title,
            len(active),
            len(valid),
            round(mae(valid), 3),
            round(auc(valid), 3),
            len(ok),
            round(mae(ok), 3),
            round(auc(ok), 3),
            controls,
        )
    for c in [0, 18, 28]:
        data = [
            (r, q)
            for _, r, q in rows
            if 7 <= (r["T"] or 0) <= 8.5 and r["crf"] == c and q["time"] is not None
        ]
        print(
            "CRF",
            c,
            len(data),
            round(mae(data), 3),
            sum(q["confirmed"] for r, q in data),
        )


if __name__ == "__main__":
    import sys

    if "--historia" in sys.argv:
        audit()
    else:
        unittest.main()

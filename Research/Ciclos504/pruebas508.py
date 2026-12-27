"""Regresión del lector y de las diferencias frente a 496."""

import json
from unittest import TestCase, main
import numpy as np
from pruebasFreno506 import row
from politica507 import classify, trial
from desarrollo507 import limit
from soporte507 import support
from metricas508 import type_error, criteria, measures
from evaluar508 import ARCHIVE, blinded
from freno506 import predict


def candidate():
    r = dict(
        row(),
        visible=dict(complete=True),
        origin=2.4,
        stability={},
        opt=0.1,
        seq=dict(arrived=0.91, sustain=0.89, support=0.9, point=8.5),
        memory=dict(
            time=8.2,
            stability=0.85,
            views=2,
            late=0.87,
            event=0.87,
            rebound=0.01,
            persistence=0.90,
        ),
    )
    r["brake"] = predict(r)
    return r


class Decision(TestCase):
    def test_herencia(self):
        for p in [dict(side=-1, t=7, at=8), dict(side=1, t=None, at=9.9)]:
            self.assertEqual(classify({"496": p}, limit())[0], p)

    def test_soporte(self):
        x = np.ones((19, 372))
        x[7, 251] = 0
        self.assertTrue(support(x)["complete"])
        for i in (251, 363):
            x[8, i] = 0
            self.assertFalse(support(x)["complete"])
            x[8, i] = 1
        x[0, 10] = np.nan
        with self.assertRaises(ValueError):
            support(x)

    def test_espera(self):
        r = candidate()
        p, _ = classify(r, limit())
        self.assertEqual(p, dict(side=1, t=None, at=r["origin"] + 9.9))
        r["visible"]["complete"] = False
        self.assertIsNone(classify(r, limit())[0])
        r["visible"]["complete"] = True
        r["seq"]["sustain"] = 0.55
        self.assertIsNone(classify(r, limit())[0])

    def test_extra_estricto(self):
        r = candidate()
        r["neural"]["errorEvent"] = 0.70
        r["brake"] = predict(r)
        self.assertTrue(r["brake"]["veto"])
        self.assertIsNone(classify(r, trial(r))[0])
        self.assertEqual(classify(r, trial(r) - 1e-6)[0]["side"], 1)
        r["residual"]["rate"] = 0.5
        self.assertIsNone(classify(r, limit())[0])

    def test_cifra_local(self):
        r = candidate()
        r.update(
            stability=dict(crossing=4.2), local=dict(end=0.01), tissue=dict(time=None)
        )
        r["memory"].update(late=0.08)
        r["neural"].update(point=5.1, late=0.01)
        r["seq"].update(support=0.12, point=5)
        p, _ = classify(r, limit())
        self.assertEqual(p["side"], -1)
        self.assertAlmostEqual(p["t"], 4.5)
        self.assertAlmostEqual(p["at"], 12.3)

    def test_errores(self):
        def record(t, side, at=10):
            p = dict(side=side, t=None if side == 1 else 7, at=at)
            return {
                "496": None,
                "508": p,
                "start": 0,
                "case": "llega" if t else "nula",
                "seed": 12,
                "T": t,
            }

        rr = [
            record(None, 1),
            record(8.3, 1, 7.5),
            record(7.99, 1),
            record(8, -1),
            record(7.5, -1),
            record(8, 1),
        ]
        self.assertEqual(
            [type_error(r, "508") for r in rr],
            ["control", "anticipado", "alarma", "corta", "fuera", None],
        )
        summary = {"total": {k: measures(rr, k) for k in ("496", "508")}}
        summary["objetivo"] = summary["total"]
        self.assertEqual(summary["total"]["508"]["new_fp"], 2)
        result = criteria(summary)
        self.assertFalse(result["falseLong"] or result["short"] or result["controls"])

    def test_ocultar_identidad(self):
        from evidencia495 import META

        rows = ARCHIVE.read_text().splitlines()
        self.assertEqual(len(rows), 432)
        for line in rows:
            r = json.loads(line)
            replaced = dict(r, **dict.fromkeys(META, "oculto"))
            q = blinded(replaced, r["neural"], r["seq"])
            self.assertFalse(set(q).intersection(META))
            for k in ("496", "508", "reason508", "memory", "brake"):
                self.assertEqual(q[k], r[k])


if __name__ == "__main__":
    main()

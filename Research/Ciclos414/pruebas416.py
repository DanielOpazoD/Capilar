"""Evidencia de color y decisiones sin usar la reserva ni archivos de video."""

import unittest

import numpy as np

from contraste416 import apply, fit
from politica418 import decide


class Evidence(unittest.TestCase):
    def setUp(self):
        self.old = {"prev412": None}
        self.m = {
            "valid": 1,
            "t": 6.8,
            "start": 2.1,
            "quality": 0.55,
            "noise": 0.60,
            "step": 0.2,
        }
        self.a = {
            "event": 0.99,
            "p8": 0.08,
            "Plong": 0.06,
            "at8": 0.94,
            "before": 7.1,
            "median": 7.2,
            "gapEnd": -3.0,
            "gapSD": 0.15,
            "ended": 0.98,
            "spread": 0.15,
        }
        self.q = {"info": 0.89, "correction": 0.005}
        self.rival = 0.98

    def read(self):
        return decide(
            self.old,
            self.m,
            self.a,
            self.q,
            self.a,
            self.rival,
            0.07,
        )[0]

    def test_vote(self):
        result = self.read()
        self.assertTrue(6.9 < result["t"] < 7.4)
        self.assertEqual(result["side"], -1)
        self.assertAlmostEqual(result["at"], 12)

    def test_long(self):
        self.old["prev412"] = {"side": 1, "t": None, "at": 12}
        self.a.update(before=7.4, median=8.34, p8=0.94, Plong=0.97, at8=0.06)
        self.assertEqual(self.read(), {"side": 1, "t": None, "at": 12.0})

    def test_ambiguous(self):
        self.a.update(p8=0.52, Plong=0.52, at8=0.5)
        self.assertIsNone(self.read())

    def test_missing(self):
        self.m["valid"] = 0
        self.assertIsNone(
            decide(self.old, self.m, self.a, self.q, self.a, self.rival, 0.1)[0]
        )

    def test_stopped(self):
        self.a["gapEnd"] = 0.7
        self.assertIsNone(self.read())

    def test_rival(self):
        self.rival = 0.03
        self.assertIsNone(self.read())
        self.old["prev412"] = {"side": -1, "t": 6.9, "at": 10.8}
        self.assertIsNone(self.read())

    def test_recovery(self):
        self.old["prev412"] = {"side": -1, "t": 4.1, "at": 10.8}
        self.assertAlmostEqual(self.read()["t"], 6.5)
        self.a["before"] = 4.9
        self.assertEqual(self.read()["t"], 4.1)

    def test_late_residual(self):
        self.m["t"] = 7.9
        self.a.update(median=8.4, p8=0.85, Plong=0.9, gap8=0.71)
        self.assertEqual(self.read()["side"], 1)
        self.a["gap8"] = -0.3
        self.assertIsNone(self.read())

    def test_outliers(self):
        rng = np.random.default_rng(418)
        x = rng.normal(size=(200, 6))
        x[:, 2] = 1
        t = np.where(x[:, 0] > 0, 7 + (x[:, 1] > 0) * 1.3, 0.0)
        p = fit(x, t, np.full(len(x), 7.6))
        y = apply(x, p)
        self.assertTrue(np.all(np.isfinite(y)))
        self.assertTrue(np.all((y[:, :2] >= 0) & (y[:, :2] <= 1)))
        for i in [0, 1, 5]:
            np.testing.assert_allclose(y[i], apply(x[i], p))
        self.assertGreater(y[t > 0, 0].mean(), y[t == 0, 0].mean())
        self.assertGreater(y[t >= 8, 1].mean(), y[t == 7, 1].mean())


if __name__ == "__main__":
    unittest.main()

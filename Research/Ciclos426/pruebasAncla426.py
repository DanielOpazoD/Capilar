"""Pruebas sintéticas de origen y aislamiento entre tomas."""

import unittest

import numpy as np

from ancla426 import COLUMNS, estimate, fit, predict


class Origin(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(426).normal(size=(5, 38, 124))
        self.prev = [dict.fromkeys(COLUMNS, 0.3) | {"speed": v} for v in range(5)]

    def test_same_tissue_scale(self):
        x = np.random.default_rng(42).normal(size=(120, 7))
        tri = np.arange(120).reshape(-1, 3)
        target = np.tile([6.5, 7.5, 8.5], 40)
        s = target - 6 + 0.5 * x[:, 0] + 0.4 * (target - 7.5)
        p = fit(s, x, target, tri)
        y = estimate(s, x, p)
        self.assertAlmostEqual((y - target).mean(), 0)
        self.assertAlmostEqual(
            (y[tri[:, 2]] - y[tri[:, 0]]).mean(), (s[tri[:, 2]] - s[tri[:, 0]]).mean()
        )

    def test_invariant(self):
        tri = np.arange(12).reshape(-1, 3)
        x = np.ones((12, 4))
        s = np.tile([-1, 0, 1], 4)
        t = s + 7.5
        np.testing.assert_allclose(estimate(s, x, fit(s, x, t, tri)), t)

    def test_independent(self):
        full = predict(self.x, [{"conjunto": r} for r in self.prev])
        single = [predict(self.x[i : i + 1], [r])[0] for i, r in enumerate(self.prev)]
        np.testing.assert_allclose(full, single, atol=1e-10)
        np.testing.assert_allclose(full[::-1], predict(self.x[::-1], self.prev[::-1]))
        self.assertEqual(full.shape, (5,))

    def test_shift(self):
        shifted = [dict(r, speed=r["speed"] + 1) for r in self.prev]
        np.testing.assert_allclose(
            predict(self.x, shifted) - predict(self.x, self.prev), 1
        )

    def test_validation(self):
        with self.assertRaises(ValueError):
            predict(self.x[:4], self.prev)
        self.prev[2]["speed"] = float("nan")
        with self.assertRaises(ValueError):
            predict(self.x, self.prev)
        self.x[1, 0, 0] = float("nan")
        with self.assertRaises(ValueError):
            predict(self.x, self.prev)

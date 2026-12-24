"""Propiedades del observador sobre señales artificiales. No necesita videos."""

import unittest

import numpy as np

from observador441 import GRID, estimate, features, predict, score, weights


def examples():
    rng = np.random.default_rng(441)
    x = rng.normal(0, 0.08, size=(4, 38, 124))
    x[:, :, 36:49] += np.linspace(0.9, 0.05, 38)[None, :, None]
    x[:, :, 80:93] += np.linspace(0.75, 0, 38)[None, :, None]
    return x


class Observer(unittest.TestCase):
    def test_input(self):
        x = examples()
        self.assertEqual(predict(x[:0]), [])
        x[0, 3, 5] = np.nan
        with self.assertRaises(ValueError):
            predict(x)
        with self.assertRaises(ValueError):
            predict(x[:, :37])

    def test_blank(self):
        self.assertEqual(
            predict(np.zeros((1, 38, 124))),
            [{"cross": 0.0, "time": 0.0, "confidence": 0.0}],
        )

    def test_independent(self):
        x = examples()
        a = predict(x)
        for i, r in enumerate(a):
            b = predict(x[i : i + 1])[0]
            for k, v in r.items():
                self.assertAlmostEqual(v, b[k], places=5)
            self.assertTrue(0 <= r["confidence"] <= r["cross"] <= 1)
            self.assertTrue(r["time"] == 0 or GRID[0] <= r["time"] <= GRID[-1])

    def test_clock_channels_ignored(self):
        x = examples()
        a = predict(x)
        x[:, :, 0:6] = 1e4
        x[:, :, 23:36] = -1e4
        self.assertEqual(a, predict(x))

    def test_equivariance_after_local_encoding(self):
        # Reordenar los bloques interiores mantiene el conjunto y la comparación final.
        x = features(examples())
        index = np.r_[np.arange(26, -1, -1), 27, 28, 29]
        w = weights()
        normal = score(x, w)
        moved = score(x[:, index], w)
        np.testing.assert_allclose(moved, normal[:, index], atol=3e-6)

    def test_temporal_translation(self):
        seq = np.ones((2, len(GRID), 2)) * 0.8
        seq[0, :10, 1] = 0.2
        seq[1, :14, 1] = 0.2
        r = estimate(seq)
        self.assertAlmostEqual(r[1, 1] - r[0, 1], 1.0)
        self.assertAlmostEqual(r[0, 1], (GRID[9] + GRID[10]) / 2)

    def test_artifact_then_return(self):
        seq = np.ones((3, len(GRID), 2)) * 0.8
        seq[0, :20, 1] = 0.2
        seq[0, 4, 1] = 0.97
        seq[1, :, 1] = 0.2
        r = estimate(seq)
        self.assertAlmostEqual(r[0, 1], (GRID[19] + GRID[20]) / 2)
        np.testing.assert_array_equal(r[1:, 1:], 0.0)


if __name__ == "__main__":
    unittest.main()

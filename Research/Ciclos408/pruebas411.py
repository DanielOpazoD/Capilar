"""Pruebas portátiles para las comparaciones ópticas de 411."""

import unittest

import numpy as np

from rival411 import _features, _params, score


def samples():
    rng = np.random.default_rng(411)
    a = rng.normal(0.015, 0.004, size=(4, 38, 124)).astype("f")
    for start in (36, 56, 80):
        a[:, :, start : start + 13] += np.linspace(0.7, 0.05, 38)[None, :, None]
    a[:, :, 69] = 0.8
    return a


class Rival(unittest.TestCase):
    def test_missing(self):
        for bad in (
            np.empty((1, 38, 125)),
            np.empty((38, 124)),
            np.full((1, 38, 124), np.nan),
        ):
            with self.assertRaises(ValueError):
                score(bad)
        self.assertEqual(score(np.empty((0, 38, 124))).shape, (0,))
        np.testing.assert_array_equal(score(np.zeros((3, 38, 124))), np.zeros(3))

    def test_values(self):
        x = samples()
        p = score(x)
        self.assertEqual(p.shape, (4,))
        self.assertTrue(np.all((0 < p) & (p < 1)))
        self.assertEqual(_features(x).shape, (4, 172))
        self.assertGreater(float(_params()["slope"]), 0)

    def test_independent(self):
        x = samples()
        p = score(x)
        np.testing.assert_allclose(p, [score(row[None])[0] for row in x], rtol=1e-12)
        np.testing.assert_allclose(
            score(x[[0, 2, 3, 1, 1]]), p[[0, 2, 3, 1, 1]], rtol=1e-12
        )

    def test_clock_blind(self):
        x = samples()
        initial = score(x)
        # Déficit, reloj y probabilidades históricos, tiempo y corrección de 402.
        x[:, :, [0, 1, 2, 23, 24, 25, 26, 27, 28, 29, 30]] = 2.5
        x[:, :, 108:] = 4
        np.testing.assert_array_equal(score(x), initial)

    def test_tissue(self):
        x = samples()
        before = score(x)
        for start in (36, 56, 80):
            x[:, -10:, start : start + 13] += 0.2
        self.assertGreater(float(np.max(abs(before - score(x)))), 1e-5)


if __name__ == "__main__":
    unittest.main()

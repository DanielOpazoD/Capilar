"""Invariantes de los relojes y del experto que fija sus pesos."""

import unittest

import numpy as np

from mezcla420 import design, predict


class Balance(unittest.TestCase):
    def test_convex(self):
        z = np.array([[1.0, 5.0], [1.0, -2.0]])
        v, p = predict(
            z, np.array([[5.0, -4.0], [20.0, 10.0]]), np.array([[4.0, 6.0], [8.0, 9.0]])
        )
        np.testing.assert_allclose(p.sum(1), 1.0)
        self.assertTrue(4 <= v[0] <= 6 and 8 <= v[1] <= 9)

    def test_invariance(self):
        rng = np.random.default_rng(12)
        x = rng.normal(size=(10, 8))
        z = design(x, 0, 1)
        w = rng.normal(size=(9, 4))
        t = rng.normal(size=(10, 4))
        batch, _ = predict(z, w, t)
        for i in range(len(x)):
            value, _ = predict(z[i], w, t[i])
            self.assertAlmostEqual(value, batch[i])
            shifted, _ = predict(z[i], w, t[i] + 2)
            self.assertAlmostEqual(shifted, value + 2)

    def test_large(self):
        z = design(np.array([-100.0, 100.0]), 0, 1)
        np.testing.assert_array_equal(z, [1, -3, 3])

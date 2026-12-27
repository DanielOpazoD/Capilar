"""Invariantes del bloque óptico y de la estimación de información."""

import unittest

import numpy as np

import informacion405 as info
from restaurar402 import restore


class Optics(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(404).normal(size=(3, 38, 96)).astype("f")

    def test_empty(self):
        self.assertFalse(restore(self.x * 0).any())

    def test_bound(self):
        y = restore(self.x)
        self.assertEqual(y.shape, (3, 38, 16))
        self.assertLessEqual(
            float(abs(y[:, :, :13] - self.x[:, :, 80:93]).max()), 0.12001
        )

    def test_independent(self):
        np.testing.assert_allclose(restore(self.x)[0], restore(self.x[:1])[0])

    def test_nonfinite(self):
        for bad in [self.x[:, :37], self.x[:, :, :95], self.x * np.nan]:
            with self.assertRaises(ValueError):
                restore(bad)

    def test_info(self):
        x = np.pad(self.x, ((0, 0), (0, 0), (0, 28)))
        scores = info.predict(x)
        self.assertTrue(np.all((scores >= 0) & (scores <= 1)))
        np.testing.assert_allclose(scores[:1], info.predict(x[:1]))
        for q in info.context(x):
            self.assertEqual(q["postVote"], 0.5)
            self.assertEqual(q["support"], 0)

    def test_fit(self):
        x = np.random.default_rng(5).normal(size=(200, 17))
        y = x[:, 1] > 0.2
        p = info.fit(x, y)
        prob = info.sigmoid(info.design(x, p["m"], p["s"]) @ p["w"])
        self.assertGreater(np.mean((prob > 0.5) == y), 0.9)


if __name__ == "__main__":
    unittest.main()

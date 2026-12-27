"""Evaluar invariantes de los cuatro grupos en perfiles de desarrollo."""

import unittest

import numpy as np
import torch

from datos378 import Y
from inferir379 import predict, raw, soft
from verificar379 import verify


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        verify()
        torch.set_num_threads(1)
        cls.x = np.load(Y / "features.npy", allow_pickle=False, mmap_mode="r")[
            :5
        ].copy()

    def test_no_peek(self):
        one = predict(self.x[:1])[0]
        many = predict(self.x)[0]
        for k in one:
            for f in one[k]:
                np.testing.assert_allclose(one[k][f], many[k][f], atol=2e-5)

    def test_light(self):
        other = self.x.copy()
        other[:, :, 36:] = 0
        delta = np.abs(raw(self.x) - raw(other)).max((1, 2))
        for i, x in enumerate(delta):
            if (i // 4) % 2:
                self.assertGreater(x, 1e-5)
            else:
                self.assertEqual(x, 0)

    def test_probability(self):
        for row in predict(self.x):
            for m in row.values():
                self.assertGreaterEqual(m["event"], 0)
                self.assertLessEqual(m["event"] + m["stop"], 1.000001)
                self.assertAlmostEqual(sum(m["density"]), 1)
                self.assertTrue(m["low"] <= m["median"] <= m["high"])
                self.assertTrue(0 <= m["p8"] <= 1)
                self.assertAlmostEqual(m["p8"], sum(m["density"][30:]))

    def test_uniform(self):
        self.assertTrue(np.isfinite(raw(np.zeros_like(self.x))).all())
        np.testing.assert_allclose(soft(np.full((2, 3), 10000.0)), 1 / 3)

    def test_invalid(self):
        bad = self.x.copy()
        bad[0, 0, 0] = np.nan
        with self.assertRaises(ValueError):
            raw(bad)
        with self.assertRaises(ValueError):
            raw(self.x[:, :-1])


if __name__ == "__main__":
    unittest.main()

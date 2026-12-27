"""Pruebas sintéticas. No abren ningún banco de examen."""

import numpy as np
import unittest
import torch
from datos import scene
from motor import Input, predict
from r84.red84 import Net
from r84.regla import apply, clocks


class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.manual_seed(9023)
        torch.set_num_threads(1)
        rng = np.random.default_rng(99)
        cls.x = scene(
            rng.uniform(0, 255, (9, 39, 15, 4)),
            rng.normal(0, 1, (9, 12, 38, 9)),
            np.zeros((9, 21)),
        )
        cls.nets = [Net(i).eval() for i in range(12)]
        cls.outputs = predict(cls.nets, cls.x)

    def test_format(self):
        self.assertEqual(self.x.shape, (9, 38, 37))
        self.assertTrue(np.isfinite(self.x).all())
        np.testing.assert_allclose(self.outputs[0].sum(2), 1, atol=1e-6)

    def test_invariance(self):
        for a, b in zip(self.outputs, predict(self.nets, self.x[::-1].copy())):
            np.testing.assert_allclose(a, b[::-1], atol=1e-6)

    def test_retention(self):
        a = Input(self.x, None, None, np.ones(9), [], [])
        before = [
            None if i % 2 else dict(t90=5.2, onset=1.0, at=10.9) for i in range(9)
        ]
        for i in range(5):
            e, _ = apply(a, before, self.outputs, dict(route=i, strength=0.5))
            self.assertEqual(list(map(bool, e)), list(map(bool, before)))
            for old, new in zip(before, e):
                if old:
                    self.assertLessEqual(abs(old["t90"] - new["t90"]), 0.2000001)

    def test_order(self):
        self.assertEqual(clocks(self.outputs)[0].shape, (9, 5))


if __name__ == "__main__":
    unittest.main()

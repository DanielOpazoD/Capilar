import unittest

import numpy as np
import torch

from inferir432 import load, raw, summarize
from train432 import targets
from verificar432 import verify


class Redes(unittest.TestCase):
    def test_limits(self):
        x = torch.zeros((4, 38, 144))
        x[:, :, 124:127] = torch.tensor([7.0, 7.5, 7.99])
        y = torch.zeros((4, 9))
        y[:, 1] = torch.tensor([0.0, 7.5, 8.0, 7.499])
        self.assertEqual(
            targets(x, y)[:, :6].tolist(),
            [[0] * 6, [1, 0, 0, 1, 1, 1], [1, 1, 0, 0, 0, 0], [1, 0, 1, 1, 1, 1]],
        )

    def test_integrity(self):
        self.assertEqual(verify(), 25600)

    def test_single(self):
        torch.set_num_threads(1)
        x = np.random.default_rng(432).normal(size=(2, 38, 144)).astype("f")
        a, b = raw(x), raw(x[:1])
        self.assertEqual(a.shape, (5, 2, 11))
        np.testing.assert_allclose(a[:, 0], b[:, 0], atol=1e-4, rtol=1e-5)
        self.assertTrue(0 < summarize(b, load())[0]["conjunto"]["joint"] < 1)
        x[0, 0, 0] = np.nan
        with self.assertRaises(ValueError):
            raw(x)

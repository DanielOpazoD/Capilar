import unittest

import numpy as np
import torch

from train438 import Model, targets
from verificar438 import verify


class Counterfactual(unittest.TestCase):
    def test_prefix(self):
        torch.set_num_threads(1)
        net = Model(3).eval()
        x = torch.randn(3, 38, 146)
        p = net.generate(x)[2]
        x[:, 24:] = torch.randn(3, 14, 146)
        x[:, :, 124:] = 42
        torch.testing.assert_close(p, net.generate(x)[2])

    def test_labels(self):
        x = torch.zeros(5, 38, 146)
        x[:, 0, 144:] = torch.tensor(
            [[6.0, 6.25], [6.0, 6.25], [6.5, 6.49], [6.25, 6.25], [6.0, 6.10]]
        )
        y = torch.zeros(5, 9)
        y[:, 1] = torch.tensor([6.0, 8.0, 6.0, 0.0, 6.0])
        a = targets(x, y)
        self.assertEqual(
            a[:, 4:8].tolist(),
            [[1, 1, 1, 0], [0, 0, 0, 0], [0, 1, 0, 1], [0, 0, 0, 0], [1, 1, 0, 0]],
        )

    def test_single(self):
        from inferir438 import raw

        torch.set_num_threads(1)
        x = np.random.default_rng(438).normal(size=(3, 38, 146)).astype("f")
        np.testing.assert_allclose(raw(x)[:, 0], raw(x[:1])[:, 0], atol=1e-4, rtol=1e-5)
        x[0, 0, 0] = np.nan
        with self.assertRaises(ValueError):
            raw(x)

    def test_weights(self):
        self.assertGreaterEqual(verify(), 1600)

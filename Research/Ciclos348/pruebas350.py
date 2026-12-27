"""Pruebas sin usar el examen ni decisiones de referencia."""

import unittest

import numpy as np
import torch
from red345 import Net
from tejido343 import GRID

from forma349 import local, membership, representation, scale
from perfil350 import augment, profile
from red350 import loss, paired_loss


class Optical(unittest.TestCase):
    def test_origin_and_shape(self):
        t = GRID[None, :, None]
        goal = np.array([1.5, 3.25, 6.0, 7.75, 8.0, 9.5])[:, None, None]
        s = 10 ** (-t / goal) * np.linspace(3, 42, 13)[None, None, :]
        for a in (1, 3.25, 0.45):
            costs, gap = profile(s * a)
            np.testing.assert_allclose(GRID[np.argmin(costs, axis=1)], goal[:, 0, 0])
            np.testing.assert_allclose(gap.min(1), 0)
        self.assertTrue(np.isfinite(profile(s * 0)[0]).all())

    def test_scale_in_noisy_tissue(self):
        rng = np.random.default_rng(349)
        z = np.zeros((38, 13))
        norm, amp, noise = scale(z)
        self.assertTrue((amp == 0).all())
        self.assertTrue(np.isfinite(representation(z, z, z, norm, noise)).all())
        v = rng.normal(0, 2, z.shape) + 10 ** (-GRID[:, None] / 4) * 25
        a = scale(v)[0]
        w = v.copy()
        w[6:] += 25
        np.testing.assert_allclose(a, scale(w)[0], atol=1.0e-6)
        self.assertEqual(membership().sum(), 127)
        self.assertTrue(np.all(membership().sum(1) == 1))

    def test_no_recovery(self):
        g = np.linspace(0, -10, 38)[:, None] * np.array([[0.2, 0.5, 1.0]])
        rest = np.full((1, 150, 3), 125.0)
        arr = (rest + 0.5) * np.exp(g[:, None, :] / 100) - 0.5
        z = {"rgb": np.concatenate([rest, arr]), "reg": np.ones((38, 127))}
        s, _, _, _ = local(z, g)
        self.assertLess(abs(s).max(), 1e-8)

    def test_counterexample(self):
        use = {
            "valid": torch.ones(7, dtype=torch.bool),
            "truth": torch.tensor([2.0, 2.0, 3.0, 3.0, -1.0, -1.0, -1.0]),
        }
        p = {"state": torch.zeros(7), "clock": use["truth"]}
        exact = paired_loss(p, use)
        p["clock"] = torch.full((7,), 2.5)
        self.assertGreater(paired_loss(p, use), exact)
        p["clock"] = torch.tensor([2.0, 3.0, 3.0, 4.0, -1.0, -1.0, -1.0])
        self.assertGreater(paired_loss(p, use), exact)

    def test_step(self):
        torch.set_num_threads(1)
        rng = np.random.default_rng(348)
        x = rng.normal(size=(14, 38, 33)).astype("f")
        v, _w = augment(x)
        np.testing.assert_allclose(v[:1], augment(x[:1])[0], atol=1e-5)
        y = {
            "valid": torch.ones(14, dtype=torch.bool),
            "truth": torch.tensor([3.0, 3.0, 4.0, 4.0, -1.0, -1.0, -1.0] * 2),
            "target": torch.zeros(14, 38),
        }
        y["valid"][3] = False
        model = Net()
        penalty = loss(model(torch.tensor(v)), y, True)
        penalty.backward()
        self.assertTrue(torch.isfinite(penalty))
        self.assertTrue(all(torch.isfinite(p.grad).all() for p in model.parameters()))


if __name__ == "__main__":
    unittest.main()

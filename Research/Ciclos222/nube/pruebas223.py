"""Propiedades del experimento 223 sin credenciales ni pesos entrenados."""

from pathlib import Path
import sys
import unittest

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from train223 import Net, amplify, local, reference
from inferir223 import infer


class Optical(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(223)
        torch.set_num_threads(1)
        self.t = torch.linspace(-0.2, 0.2, 38)
        self.r = torch.zeros(2, 38, 2, 7)
        self.p = torch.zeros(2, 38, 13, 4)
        self.p[..., 1] = self.t[:, None]

    def test_no_gain_when_constant(self):
        x = torch.full((1, 38, 13, 2), 0.15)
        z, g = amplify(x)
        torch.testing.assert_close(g, torch.ones_like(g))
        torch.testing.assert_close(x, z)

    def test_noise_and_detail(self):
        x = self.t[None, :, None, None] + torch.rand(1, 1, 13, 2)
        noise = 0.10 * (1 - 2 * (torch.arange(38) % 2))
        z, g = amplify(x)
        _, noisy = amplify(x + noise[None, :, None, None])
        self.assertTrue(((1 <= noisy) & (noisy < g) & (g <= 3)).all())
        torch.testing.assert_close(
            z - z.mean(2, keepdim=True), x - x.mean(2, keepdim=True)
        )

    def test_leakage(self):
        r, p = self.r, self.p
        r[:, :, 0, 1] = 0.5 * self.t
        base, w = reference(p, r)
        self.assertTrue((w[..., 0] < 0.5).all())
        self.assertTrue(((0.08 <= w) & (w <= 0.92)).all())
        torch.testing.assert_close(w.sum(-1), torch.ones_like(w[..., 0]))
        swapped, weights = reference(p, r.flip(2))
        torch.testing.assert_close(base, swapped)
        torch.testing.assert_close(weights, w.flip(2))

    def test_common_leak_is_not_identifiable(self):
        self.r[..., 1] = 0.5 * self.t[:, None]
        _, w = reference(self.p, self.r)
        torch.testing.assert_close(w, torch.full_like(w, 0.5))

    def test_reference_quality(self):
        self.r[:, :, 1, 6] = 1.0
        _, w = reference(self.p, self.r)
        self.assertTrue((w[..., 1] > w[..., 0]).all())

    def test_common_exposure(self):
        x = torch.rand(2, 38, 92)
        y = x.clone()
        light = torch.rand(2, 38, 1, 3)
        y[:, :, :14].unflatten(-1, (2, 7))[..., :3] += light
        y[:, :, 14:66].unflatten(-1, (13, 4))[..., :3] += light
        # La invariancia aplica a la rama cromática. La red también recibe RGB sin corregir.
        for a in (True, False):
            for b in (True, False):
                torch.testing.assert_close(local(x, a, b)[2], local(y, a, b)[2])

    def test_forward_backward(self):
        for family in range(4):
            x = torch.rand(3, 38, 92, requires_grad=True)
            m = Net(2 * family)
            self.assertEqual((m.gain, m.independent), (family % 2 == 1, family >= 2))
            scores, conf, mean, var, near, q = m(x, aux=True, optical=True)
            self.assertEqual(tuple(scores.shape), (3, 39))
            self.assertEqual(tuple(q.shape), (3, 38, 3))
            self.assertTrue((conf[:, 0] <= conf[:, 1]).all())
            self.assertTrue(((mean > 0) & (mean < 10) & (var >= 0)).all())
            (mean.sum() + conf.sum() + q.sum() + near.sum() + scores.sum()).backward()
            self.assertTrue(x.grad.isfinite().all())
            self.assertTrue(
                all(
                    t.grad is not None and t.grad.isfinite().all()
                    for t in m.parameters()
                )
            )

    def test_contract(self):
        self.assertEqual(infer(torch.empty(0, 38, 92)).shape, (0, 4, 156))
        with self.assertRaises(ValueError):
            infer(torch.empty(3, 38, 93))
        with self.assertRaises(ValueError):
            infer(torch.full((3, 38, 92), float("nan")))


if __name__ == "__main__":
    unittest.main()

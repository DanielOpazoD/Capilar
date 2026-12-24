"""Pruebas de las tareas de entrenamiento, sin abrir el examen."""

import unittest

import numpy as np
import torch

from datos414 import attach
from nube.entrenar414 import assign
from train414 import Model, objective, paired_loss, residual_loss, shape_loss


class Training(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(835)

    def test_schedule(self):
        self.assertEqual(
            sorted(i for a in (0, 1) for b in (0, 1) for i in assign(a, b)),
            list(range(16)),
        )
        for a in (0, 1):
            for b in (0, 1):
                self.assertEqual({i % 4 for i in assign(a, b)}, {2 * a + b})

    def test_shift(self):
        t = torch.tensor([6.0, 7.0, 8.0])
        self.assertAlmostEqual(float(paired_loss(t, t)), float(paired_loss(t - 4, t)))
        self.assertLess(paired_loss(t, t), paired_loss(t.flip(0), t))
        self.assertLess(paired_loss(t, t), paired_loss(t * 0.5, t))

    def test_time_distribution(self):
        b = torch.arange(38) * 0.25 + 0.5
        z = torch.zeros(2, 38)
        self.assertEqual(float(shape_loss(z, b)), 0)
        z[1, 9] = 10
        self.assertGreater(float(shape_loss(z, b)), 0)
        self.assertAlmostEqual(float(shape_loss(z, b)), float(shape_loss(z.flip(0), b)))

    def test_gap(self):
        d = torch.tensor([[0.15, 0.1, 0.05, 0.30], [0.9, 0.9, 0.9, 0.9]])
        v = torch.tensor([1.0, 0.0])
        gap = torch.tensor([[5.0, 0.0, -5.0, 6.0], [0.0, 0.0, 0.0, 0.0]])
        self.assertAlmostEqual(float(residual_loss(gap, d, v)), 0)
        self.assertGreater(float(residual_loss(-gap, d, v)), 0)
        self.assertAlmostEqual(float(residual_loss(gap, d, 0 * v)), 0)

    def test_training(self):
        x = torch.randn(80, 38, 124)
        y = torch.zeros(80, 44)
        y[-36:, 0] = torch.tensor([5.0, 7.0, 8.0] * 12)
        y[-60:-36, 0] = 7
        y[6:12, 1] = 1
        net = Model(True, True)
        for arm in range(4):
            net.zero_grad()
            loss = objective(net, x, y, 6, True, arm)
            loss.backward()
            self.assertTrue(torch.isfinite(loss))
            self.assertTrue(
                all(
                    torch.isfinite(p.grad).all()
                    for p in net.parameters()
                    if p.grad is not None
                )
            )
            self.assertTrue(torch.all(net.speed[-1].weight.grad.abs().sum(1) > 0))
            self.assertEqual(net.residual[-1].weight.grad is not None, bool(arm & 2))
        net.eval()
        with torch.no_grad():
            self.assertEqual(torch.cat(net(x), dim=1).shape, (80, 285))
            self.assertEqual(
                float(objective(net, x, y, arm=0)), float(objective(net, x, y, arm=3))
            )

    def test_indices(self):
        y = np.zeros((5, 42), dtype="f")
        y[:, 0] = [8, 0, 7, 6, 7]
        y[:, -1] = [-1, 2, 1, -1, -1]
        y[4, 2] = 1
        tr = {k: np.ones(5) for k in ("motion", "crf", "seed", "light")}
        tr.update(
            double=y[:, 2],
            labels=y,
            T=y[:, 0],
            X=np.arange(5),
            trios=np.array([[3, 2, 0]]),
            formas=np.array([[2, 4]]),
        )
        x, w = attach(np.array([10]), np.full((1, 43), -1, dtype="f"), tr)
        np.testing.assert_array_equal(x, [10, 3, 2, 0, 1, 4])
        np.testing.assert_array_equal(w[:, -3], [-1, -1, 5, -1, -1, 2])
        np.testing.assert_array_equal(w[:, -1], [-1, -1, 4, -1, 2, -1])
        np.testing.assert_array_equal(w[:, -2], [-1, 0, 1, 2, -1, -1])
        tr["light"][4] = 0
        with self.assertRaises(AssertionError):
            attach(np.empty(0), np.empty((0, 43)), tr)


if __name__ == "__main__":
    unittest.main()

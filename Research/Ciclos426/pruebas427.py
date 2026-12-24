"""Comprobaciones de entrenamiento sin acceder al ensayo de 430."""

import unittest

import torch

from nube.entrenar426 import assign
from train426 import Model, crossing_loss, objective, restore_loss


class Loss(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(430)

    def test_schedule(self):
        self.assertEqual(
            sorted(i for m in range(2) for w in range(2) for i in assign(m, w)),
            list(range(16)),
        )
        for m in range(2):
            for w in range(2):
                self.assertEqual([i // 4 for i in assign(m, w)], [0, 1, 2, 3])

    def test_crossing(self):
        cls = torch.tensor([[0.0, 0.0, 4.0], [0.0, 4.0, 0.0]])
        gap = torch.tensor([[-1.0, -1.0], [0.1, 0.1]])
        loss = crossing_loss(cls, gap, 1)
        for alt in (cls.flip(0), cls[[0, 0]], cls[[1, 1]]):
            self.assertLess(loss, crossing_loss(alt, gap, 1))
        self.assertLess(loss, crossing_loss(cls, gap.flip(0), 1))

    def test_teacher(self):
        x = [torch.randn(192, n, requires_grad=True) for n in (3, 38, 38)]
        y = torch.rand(192, 45)
        loss = restore_loss(*x, y)
        loss.backward()
        for q in x:
            self.assertTrue(torch.isfinite(q.grad).all())
            self.assertEqual(float(q.grad[::2].abs().sum()), 0)
            self.assertGreater(float(q.grad[81:112:2].abs().sum()), 0)
            self.assertEqual(float(q.grad[112:].abs().sum()), 0)
            self.assertEqual(float(q.grad[:80].abs().sum()), 0)

    def test_perfect_copy(self):
        y = torch.rand(192, 45)
        z = [torch.randn(96, n).repeat_interleave(2, 0) for n in (3, 38, 38)]
        self.assertAlmostEqual(float(restore_loss(*z, y)), 0.0, places=6)

    def test_gradients(self):
        net = Model(True, True)
        x = torch.randn(192, 38, 124)
        y = torch.rand(192, 45)
        y[:, 1:3] = 0
        y[:, 0] = 6.7
        y[40:80, 1] = 1
        y[40:80, 0] = 0
        y[-36:, 0] = torch.tensor([6.5, 7.5, 8.5] * 12)
        self.assertEqual(torch.cat(net(x), 1).shape, (192, 298))
        for arm in range(4):
            net.zero_grad()
            loss = objective(net, x, y, 40, True, arm)
            loss.backward()
            self.assertTrue(torch.isfinite(loss))
            self.assertTrue(
                all(
                    torch.isfinite(p.grad).all()
                    for p in net.parameters()
                    if p.grad is not None
                )
            )
        net.eval()
        with torch.no_grad():
            self.assertEqual(
                float(objective(net, x, y, arm=0)), float(objective(net, x, y, arm=3))
            )

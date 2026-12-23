"""Controles de las diferencias temporales y de la población de entrenamiento."""

import unittest

import numpy as np
import torch

from datos408 import merge
from nube.entrenar408 import assign
from train408 import Model, objective, paired_loss


class Velocity(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(42)

    def test_schedule(self):
        self.assertEqual(
            sorted(i for a in (0, 1) for b in (0, 1) for i in assign(a, b)),
            list(range(16)),
        )

    def test_direction_and_scale(self):
        logits = torch.eye(3) * 100
        truth = torch.tensor([6.0, 7.0, 8.0])
        self.assertLess(
            paired_loss(logits, truth, truth, True, False),
            paired_loss(logits.flip(0), truth, truth, True, False),
        )
        self.assertAlmostEqual(
            paired_loss(logits, truth, truth, False, True).item(), 0.0
        )
        self.assertGreater(paired_loss(logits, truth / 2, truth, False, True), 0)
        self.assertAlmostEqual(
            paired_loss(logits, truth + 1, truth, False, True).item(), 0.0
        )

    def test_gradients(self):
        x = torch.randn(48, 38, 124)
        y = torch.zeros(48, 43)
        y[-36:, 0] = torch.tensor([6.0, 7.0, 8.0] * 12)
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

    def test_permutation(self):
        y = np.zeros((4, 42), dtype="f")
        y[:, 0] = [8, 0, 7, 6]
        y[:, -1] = [-1, 2, 1, -1]
        fake = {k: np.ones(4) for k in ("double", "motion", "crf", "seed")}
        fake.update(labels=y, T=y[:, 0], X=np.arange(4), trios=np.array([[3, 2, 0]]))
        x, yy = merge(np.empty(0), np.empty((0, 42)), fake)
        np.testing.assert_array_equal(x, [3, 2, 0, 1])
        np.testing.assert_array_equal(yy[:, -1], [-1, 3, -1, 1])
        np.testing.assert_array_equal(yy[:, -2], [0, 1, 2, -1])

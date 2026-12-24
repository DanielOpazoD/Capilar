"""Pruebas de las tareas de entrenamiento, sin abrir el examen."""

import unittest

import numpy as np
import torch

from nube.entrenar420 import assign
from train420 import (
    Model,
    objective,
    order_loss,
    paired_loss,
    residual_loss,
    shape_loss,
    spatial_loss,
)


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
            self.assertTrue(net.residual[-1].weight.grad is not None)
            self.assertEqual(net.zone[-1].weight.grad is not None, bool(arm & 2))
        net.eval()
        with torch.no_grad():
            self.assertEqual(torch.cat(net(x), dim=1).shape, (80, 298))
            self.assertEqual(
                float(objective(net, x, y, arm=0)), float(objective(net, x, y, arm=3))
            )

    def test_gradient(self):
        d = torch.ones(2, 38) * 0.15
        d[0, -7:] = 0.06
        gap = (d - 0.1) * 100
        self.assertLess(order_loss(gap, d, 1), order_loss(gap.flip(0), d, 1))
        self.assertEqual(float(order_loss(gap, d.flip(0), 1)), 0.0)

    def test_points(self):
        d = torch.ones(2, 38) * 0.15
        d[0, -7:] = 0.06
        x = torch.zeros(2, 38, 124)
        x[1, -7:, 36:49] = 0.10
        votes = torch.ones(2, 13)
        votes[1] *= -1
        self.assertLess(
            spatial_loss(votes, x, d, 1), spatial_loss(votes.flip(0), x, d, 1)
        )
        self.assertGreater(
            spatial_loss(votes, x, d, 1), spatial_loss(votes, x.flip(0), d, 1)
        )
        net = Model(True, True).eval()
        order = torch.randperm(13)
        u = torch.randn(3, 38, 124)
        v = u.clone()
        for start in [36, 80]:
            v[:, :, start : start + 13] = u[:, :, start + order]
        torch.testing.assert_close(net.spatial(v), net.spatial(u)[:, order])

    def test_ranges(self):
        from datos420 import HERE, json
        from inferir420 import summarize

        cal = json.loads((HERE.parent / "Ciclos414/Calibracion414.json").read_text())
        x = np.zeros((16, 3, 298), np.float32)
        x[:, :, 208] = [0.50, 1.0, 1.25]
        x[:8, :, 285:] = -99
        out = summarize(x, cal)
        self.assertEqual([r["conjunto"]["anchored"] for r in out], [7.5, 8.0, 8.25])
        self.assertIsNone(out[1]["ancla"]["zoneVote"])
        self.assertEqual(out[0]["conjunto"]["zoneVote"], 0.5)
        with self.assertRaises(ValueError):
            summarize(x[:, :, :285], cal)
        x[0, 0, 0] = np.nan
        with self.assertRaises(ValueError):
            summarize(x, cal)

    def test_splice(self):
        from capas421 import intervene, margin, stages

        net = Model(True, True).eval()
        x = torch.randn(4, 38, 124)
        with torch.inference_mode():
            a, b = margin(net, list(stages(net, x))[-1]).chunk(2)
            for j, h in enumerate(stages(net, x)):
                np.testing.assert_allclose(
                    intervene(net, h, j, 0, 0), (a - b).numpy(), atol=1e-5
                )
                np.testing.assert_allclose(
                    intervene(net, h, j, 0, 38), (b - a).numpy(), atol=1e-5
                )

    def test_clock_shift(self):
        from inferir420 import clock_shift

        x = np.ones((2, 38, 124), dtype="f")
        x[:, :, 23] = np.arange(38) * 0.25 + 0.5
        x[:, :, 26] = 6.0
        x[:, :, 24] = x[:, :, 23] - x[:, :, 26]
        x[:, :, 25] = np.tanh(x[:, :, 24] * 1.8)
        a = clock_shift(x, 0.5)
        self.assertTrue((x[:, :, 26] == 6.0).all())
        np.testing.assert_allclose(a[:, :, 23] - a[:, :, 24], a[:, :, 26])
        np.testing.assert_array_equal(a[:, :, :24], x[:, :, :24])
        np.testing.assert_array_equal(a[:, :, 27:], x[:, :, 27:])
        np.testing.assert_allclose(clock_shift(a, -0.5), x)
        with self.assertRaises(ValueError):
            clock_shift(x, np.nan)


if __name__ == "__main__":
    unittest.main()

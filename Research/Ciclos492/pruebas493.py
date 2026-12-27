"""Separación paramétrica y temporal de los dos problemas de aprendizaje."""

import unittest
import torch
from train494 import Model, moments, objective, sample_weights
from inferir493 import retrospective


class Redes(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(493)
        self.m = Model(1).eval()
        self.x = torch.randn(4, 19, 372)

    def test_independientes(self):
        a, w, t = self.m(self.x)
        (a.mean() + w.mean()).backward()
        for m in (self.m.date, self.m.clock):
            self.assertTrue(all(p.grad is None for p in m.parameters()))
        self.m.zero_grad(set_to_none=True)
        self.m(self.x)[-1].sum().backward()
        for m in (self.m.detect, self.m.confirm, self.m.status):
            self.assertTrue(all(p.grad is None for p in m.parameters()))

    def test_sin_futuro(self):
        a = self.m(self.x)[1]
        for j in [1, 8, 15, 18]:
            y = self.x.clone()
            y[:, j:] += torch.randn_like(y[:, j:]) * 4
            b = self.m(y)[1]
            torch.testing.assert_close(
                a[:, :, : 2 * j], b[:, :, : 2 * j], atol=1e-6, rtol=0
            )
        y = self.x.clone()
        y[:, 11, 124:248] += 5
        torch.testing.assert_close(a[:, :, :23], self.m(y)[1][:, :, :23])

    def test_confirmacion_sin_retrasar(self):
        w = torch.zeros((4, 38))
        for k in range(4):
            w[k, 30 + 2 * k :] = 0.90
        p = retrospective(w)
        self.assertEqual(p["first"], [8] * 4)
        self.assertTrue(all(t > 0.89 for t in p["at8"]))
        self.assertLess(retrospective(w * 0.2)["last"][0], 0.70)
        self.assertEqual(retrospective(w * 0.2)["first"], [None] * 4)

    def test_limite(self):
        w = torch.zeros((4, 38))
        for k in range(4):
            w[k, 33 + 2 * k :] = 1.0
        self.assertEqual(retrospective(w)["first"], [8.75, 8.75, 8.75, None])
        with self.assertRaises(ValueError):
            retrospective(w[:, :36])

    def test_causalidad_interna(self):
        for model in (self.m.detect, self.m.date):
            x = self.m.inputs(self.x).detach().requires_grad_(True)
            model(x)[:, :, 30].sum().backward()
            self.assertEqual(torch.count_nonzero(x.grad[:, :, 31:]), 0)
            self.assertGreater(torch.count_nonzero(x.grad[:, :, 30]), 0)

    def test_masa(self):
        c = self.m(self.x)[2]
        self.assertEqual(c.shape, (4, 77))
        p, m, b, s = moments(c, self.m.bins)
        torch.testing.assert_close(p.sum(1), torch.ones(4))
        self.assertTrue(torch.all((b > 0) & (b < 8)))
        self.assertTrue(torch.all((s >= 0) & (s <= 1)))

    def test_sin_duracion_para_controles(self):
        y = torch.zeros(4, 42)
        objective(self.m, self.x, y).backward()
        self.assertTrue(
            all(torch.count_nonzero(p.grad) == 0 for p in self.m.date.parameters())
        )
        self.assertGreater(torch.count_nonzero(self.m.status[0].weight.grad), 0)

    def test_mezclas(self):
        t = torch.tensor([3.0, 5.0, 6.0, 7.0, 7.5, 7.9, 8.0, 8.5, 8.6])
        self.assertEqual(sample_weights(t, 0).tolist(), [1.0] * len(t))
        for arm, expected in (
            (1, [1, 1, 1, 1, 1]),
            (2, [2, 2, 1, 0.5, 0.5]),
            (3, [0.5, 0.5, 1, 2, 2]),
        ):
            w = sample_weights(t, arm)
            self.assertEqual(
                [sum(w[i : i + 2]).item() for i in range(0, 9, 2)], expected
            )

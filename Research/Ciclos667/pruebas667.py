import unittest

import numpy as np
import torch

import evaluar671 as ev
import inferir674
from banco671 import SPLITS, jobs
from factorial667 import render
from red669 import Clock, maps, objective


class Factorial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.data = render(13, 17000000)

    def test_design(self):
        z, q, pos, t, y = self.data
        self.assertEqual(z.shape, (104, 121, 21, 3))
        for x in [q, pos, t, y[:, :, 0], y[:, :, 3]]:
            pair = x.unflatten(0, (-1, 2, 4))
            torch.testing.assert_close(pair[:, 0], pair[:, 1], equal_nan=True)
        # Cada efecto óptico actúa con igual intensidad sobre cuatro estados.
        a = z.unflatten(0, (-1, 2, 4))
        delta = a[:, 1] - a[:, 0]
        torch.testing.assert_close(
            delta, delta[:, :1].expand_as(delta), atol=2.0e-6, rtol=0
        )
        self.assertGreater(delta.std().item(), 0.01)

    def test_truth_and_closure(self):
        z, _q, _pos, t, y = self.data
        torch.testing.assert_close(y[:, :, :3].sum(2), z[:, 20:, :13, 0].mean(2))
        self.assertTrue(torch.equal(y[:, 80, 3] >= 0.9, t <= 8))
        self.assertTrue(torch.equal(y[:, 100, 3] >= 0.9, t <= 10))
        self.assertTrue((y[3::4, :, 0] == 0).all())
        self.assertTrue((y[1::4, :, 3].amax(1) < 0.9).all())

    def test_challenge(self):
        z, q, pos, t, y = render(13, 17000000, held=True)
        torch.testing.assert_close(t, self.data[3])
        torch.testing.assert_close(y[:, :, 0], self.data[4][:, :, 0])
        self.assertFalse(torch.equal(z, self.data[0]))
        self.assertTrue(torch.isfinite(maps(z, q, pos)).all())

    def test_splits(self):
        seen = set()
        for name in SPLITS:
            for _, first, count in SPLITS[name]:
                group = set(range(first, first + count))
                self.assertFalse(group & seen)
                seen.update(group)
            self.assertEqual(
                32 * len(list(jobs(name))), sum(x[2] for x in SPLITS[name])
            )

    def test_individual(self):
        z, q, pos, _t, _y = self.data
        nets = [Clock(i % 2).eval() for i in range(4)]
        a = inferir674.infer(nets, z[:8], q[:8], pos[:8])
        b = inferir674.infer(nets, z[3:4], q[3:4], pos[3:4])
        for u, v in zip(a, b, strict=True):
            np.testing.assert_allclose(u[3], v[0], atol=1e-5)

    def test_backward(self):
        z, q, pos, t, y = self.data
        for phys in (True, False):
            model = Clock(phys)
            out = model(maps(z, q, pos))
            loss = objective(out, t, y, torch.arange(1, 101) / 10)
            loss.backward()
            self.assertTrue(torch.isfinite(loss))
            for p in model.parameters():
                self.assertTrue(torch.isfinite(p.grad).all())

    def test_censor(self):
        # Para una cota de 10 s se integra toda la masa posterior.
        logits = torch.zeros(1, 102)
        logits[0, 100] = 4
        loss = lambda x, t: objective(
            (x, None), torch.tensor([t]), None, torch.arange(1, 101) / 10
        )
        other = logits.flip(1).clone().zero_()
        other[0, 101] = 4
        torch.testing.assert_close(loss(logits, 11.0), loss(other, 11.0))
        self.assertLess(loss(other, float("inf")), loss(logits, float("inf")))

    def test_point(self):
        p = np.zeros((1, 102))
        p[0, [75, 79, 80, 101]] = [0.1, 0.3, 0.2, 0.4]
        time, score = inferir674.point(p)
        self.assertEqual(time[0], 8)
        self.assertAlmostEqual(score[0], 0.4)

    def test_threshold_and_count(self):
        t = np.array([3.0, 6.5, np.inf, 9.0, np.inf])
        old = np.array([np.nan, np.nan, 3.0, np.nan, np.nan])
        pred = np.tile(
            np.array([[3, 0.95], [7, 0.9], [5, 0.999], [5, 0.85], [1, 0.88]])[:, None],
            (1, 3, 1),
        )
        plan = ev.calibrate((None, None, None, t, old, pred, None))
        self.assertEqual(plan["candidatos"]["668"]["corte"], 0.9)
        self.assertEqual(plan["candidatos"]["668"]["ganancia"], 1)
        s = ev.scores(t, old, np.array([3.0, 7.0, np.nan, 2.0, 3.0]), np.arange(5))
        self.assertEqual(
            (s["fp"], s["fpNuevos"], s["fpEliminados"], s["anticipadasNuevas"]),
            (1, 1, 1, 1),
        )
        self.assertEqual((s["aciertos"], s["errores"]), (1, 1))

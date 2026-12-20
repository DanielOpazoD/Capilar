"""Controles previos en 143 y datos inventados, sin acceder al nuevo examen."""

import unittest
from unittest.mock import patch
import numpy as np, torch
from bancos156 import source, policy148
from lector148 import screen
from inferir157 import infer
from pesos157 import load
from r157.red157 import Net
from confirmar159 import inputs
from reloj159 import finish, motion
from atlas158 import regularize


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.x = np.array(np.load(source("143") / "x.npy", mmap_mode="r")[::31])
        cls.x[:, :, :172] = 0
        cls.y = infer(cls.x, False, False)

    def test_direct_light(self):
        v = self.x.copy()
        delta = np.random.default_rng(159).normal(0, 0.17, v.shape[:2] + (3,))
        for j in [178, 185, *range(192, 244, 4)]:
            v[:, :, j : j + 3] += delta
        alt = infer(v, False, False)
        for k in self.y:
            np.testing.assert_allclose(alt[k][:, 2], self.y[k][:, 2], atol=0.0001)

    def test_no_future(self):
        v = self.x.copy()
        v[:, 20:] *= -2
        y = infer(v, False, False)
        for k in y:
            np.testing.assert_allclose(
                self.y[k][:, :, :20], y[k][:, :, :20], atol=1.0e-5
            )
        np.testing.assert_array_equal(motion(v)[:, :20], motion(self.x)[:, :20])

    def test_no_clock(self):
        with patch("reloj159.features", side_effect=AssertionError):
            out = finish(np.zeros(2, bool), *([None] * 10))
            self.assertEqual(out, ([None, None], [None, None]))

    def test_restore_cannot_admit(self):
        with patch.object(Net, "project", side_effect=AssertionError):
            n = infer(self.x, False, False)
            a, m, f, _ = screen(self.x, policy148())
            before = inputs(n, self.y, f, m, np.ones(len(a)), a)
            q = {k: v.copy() for k, v in self.y.items()}
            for v in q.values():
                v[:, 1::2] = 1.0e6
            after = inputs(n, q, f, m, np.ones(len(a)), a)
            for x, y in zip(before, after, strict=True):
                np.testing.assert_array_equal(x, y)

    def test_no_task_gradients(self):
        m = Net(3)
        x = torch.from_numpy(self.x[:3]).float()
        m(x)[1].mean().backward()
        self.assertTrue(all(p.grad is None for p in m.restore.parameters()))
        m.supervise(x[:, :, 178:], x.flip(0)[:, :, 178:], 1).backward()
        self.assertGreater(float(m.restore[-1].weight.grad.abs().sum()), 0)
        adj = (
            m.recover(x[:, :, 178:]) - x[:, :, 192:].reshape(3, 38, 13, 4)[:, :, :, :3]
        )
        self.assertLessEqual(float(adj.detach().abs().max()), 0.180001)

    def test_batch(self):
        self.assertEqual([m.family for m in load()], [i // 3 for i in range(12)])
        subset = infer(self.x[::5], False, False)
        for k in self.y:
            np.testing.assert_allclose(subset[k], self.y[k][::5], atol=2.0e-5)

    def test_geometry(self):
        rng = np.random.default_rng(158)
        p = rng.normal(size=(150, 2))
        xy = p + rng.normal(size=(150, 2))
        q = rng.random(150)
        y = regularize(xy, q, p)
        np.testing.assert_array_equal(y[127:], xy[127:])
        np.testing.assert_array_equal(regularize(xy, q * 0, p), xy)
        self.assertLessEqual(float(np.linalg.norm(y - xy, axis=1).max()), 0.550001)
        np.testing.assert_allclose(regularize(xy + 3, q, p + 3), y + 3, atol=1.0e-6)


if __name__ == "__main__":
    unittest.main()

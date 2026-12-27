"""Intervenciones sobre desarrollo histórico. Nunca abrir los lotes de examen."""

from unittest.mock import patch
import unittest
import numpy as np, torch
from bancos150 import source, policy148
from lector148 import screen
from confirmar153 import evidence
from inferir152 import infer
from pesos152 import load
from reloj153 import finish
from r152.red152 import Net


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.x = np.array(np.load(source("143") / "x.npy", mmap_mode="r")[::29])
        cls.x[:, :, :172] = 0
        cls.y = infer(cls.x, False, False)

    def test_illumination(self):
        z = self.x.copy()
        common = np.random.default_rng(741).normal(0, 0.2, z.shape[:2] + (3,))
        for j in [178, 185, *range(192, 244, 4)]:
            z[:, :, j : j + 3] += common
        v = infer(z, False, False)
        for k in self.y:
            np.testing.assert_allclose(v[k][:, 2:], self.y[k][:, 2:], atol=1e-4)
        self.assertGreater(abs(v["vote"][:, :2] - self.y["vote"][:, :2]).max(), 0.001)

    def test_inputs(self):
        z = self.x.copy()
        z[:, :, :172] = 32
        v = infer(z, False, False)
        for k in self.y:
            np.testing.assert_array_equal(v[k], self.y[k])

    def test_no_future(self):
        z = self.x.copy()
        z[:, 20:] *= -2
        v = infer(z, False, False)
        for k in self.y:
            np.testing.assert_allclose(v[k][:, :, :20], self.y[k][:, :, :20], atol=1e-5)

    def test_no_forecast(self):
        with patch.object(Net, "project", side_effect=AssertionError):
            n = infer(self.x, False, False)
            a, m, f, _ = screen(self.x, policy148())
            _, b = evidence(n, m, f)
            self.assertTrue(np.all(f["persistent"][b | a]))

    def test_no_clock(self):
        with patch("reloj153.features", side_effect=AssertionError):
            a, b = finish(np.zeros(2, bool), None, None, None, None, None, None, None)
            self.assertEqual(a, [None, None])
            self.assertEqual(a, b)

    def test_replicas(self):
        self.assertEqual([m.family for m in load()], [i // 3 for i in range(12)])
        small = infer(self.x[::7], False, False)
        for k in self.y:
            np.testing.assert_allclose(small[k], self.y[k][::7], atol=2e-5)


if __name__ == "__main__":
    unittest.main()

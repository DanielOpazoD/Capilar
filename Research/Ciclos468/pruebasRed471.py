"""Comprobar máscaras, invariancia común y pesos sin reiniciar entrenamiento."""

import unittest
import torch
import numpy as np
from train471 import perturb, objective
from inferir471 import load, predict


class PruebasRed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.manual_seed(472)
        cls.x = torch.randn(6, 19, 124) * 0.03
        cls.x[:, :, 3:116:4] = 1
        cls.x[:, :, 122:] = 1

    @torch.no_grad()
    def test_luz_global(self):
        # Los cuatro testigos reciben exactamente el mismo cambio logarítmico.
        y = self.x.clone()
        y[:, :, :116].view(6, 19, 29, 4)[:, :, :, :3] += torch.randn(6, 19, 1, 3) * 0.03
        for i in (0, 4, 8, 12):
            a, b = load(i)(self.x)
            c, d = load(i)(y)
            torch.testing.assert_close(a, c, atol=2e-5, rtol=1e-5)
            torch.testing.assert_close(b, d, atol=2e-5, rtol=1e-5)

    def test_local(self):
        base = self.x.clone()
        base[0, :, :100] = 0
        y = perturb(load(4), base)
        self.assertTrue(torch.equal(base[:, :, 100:], y[:, :, 100:]))
        self.assertTrue(torch.equal(base[0], y[0]))
        self.assertFalse(torch.equal(base[1:], y[1:]))

    def test_validez(self):
        x = self.x.numpy().copy()
        with self.assertRaises(ValueError):
            predict(x[:, :18])
        with self.assertRaises(ValueError):
            predict(x[:0])
        x[3, 1, 8] = np.nan
        with self.assertRaises(ValueError):
            predict(x)

    def test_lote(self):
        x = self.x.numpy()
        rows = predict(x)
        for row, v in zip(rows, x, strict=True):
            single = predict(v[None])[0]
            for k in ["event", "late", "light", "joint", "point", "at8"]:
                self.assertAlmostEqual(row[k], single[k], places=4)

    @torch.no_grad()
    def test_objetivo(self):
        y = torch.zeros(6, 23)
        y[:, 0] = torch.tensor([0, 0, 1, 6, 7.99, 8.0])
        y[0, 1] = 1
        y[0, 4:] = 0.895
        for i in [0, 4, 8, 12]:
            self.assertTrue(torch.isfinite(objective(load(i), self.x, y, True)))

    def test_sin_imagen(self):
        out = predict(np.zeros((1, 19, 124), dtype="f"))[0]
        self.assertEqual(out["support"], 0.0)


if __name__ == "__main__":
    unittest.main()

"""Pruebas locales de los cuatro brazos y de la estimación regional."""

import unittest
import numpy as np
import torch
from train477 import slow, objective
from datos476 import distortion
from inferir477 import load, predict


class Red(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.manual_seed(478)
        cls.x = torch.randn(8, 19, 124) * 0.02
        cls.x[:, :, 3:116:4] = 1
        cls.x[:, :, 122:] = 1

    def test_mascara(self):
        x = self.x.numpy()[0]
        np.testing.assert_array_equal(distortion(x, x), np.zeros(25))
        y = x.copy()
        y[-8:, 3] = 0
        y[-8:, 5] += 0.07
        self.assertEqual(distortion(y, x)[0], -1)
        self.assertEqual(distortion(y, x)[1], 1)

    def test_entrada(self):
        x = self.x.numpy().copy()
        with self.assertRaises(ValueError):
            predict(x[:, :18])
        with self.assertRaises(ValueError):
            predict(x[:0])
        x[2, 4, 2] = np.nan
        with self.assertRaises(ValueError):
            predict(x)

    def test_lote(self):
        x = self.x.numpy()
        for item, v in zip(predict(x), x, strict=True):
            single = predict(v[None])[0]
            for k in ["point", "event", "late", "loss", "joint", "stop"]:
                self.assertAlmostEqual(item[k], single[k], places=4)
            self.assertEqual(len(item["regional"]), 25)

    def test_invisible(self):
        item = predict(np.zeros((1, 19, 124), dtype="f"))[0]
        self.assertIsNone(item["loss"])
        self.assertEqual(item["support"], 0.0)

    @torch.no_grad()
    def test_luz_comun(self):
        y = self.x.clone()
        y[:, :, :116].view(8, 19, 29, 4)[:, :, :, :3] += torch.randn(8, 19, 1, 3) * 0.02
        for i in range(0, 16, 4):
            for before, after in zip(load(i)(self.x), load(i)(y), strict=True):
                torch.testing.assert_close(before, after, atol=3e-5, rtol=2e-5)

    def test_pares(self):
        x = torch.cat([self.x[:4]] * 2)
        y = torch.zeros(8, 48)
        y[:4, 0] = 8.2
        y[4:, 1] = 1
        y[:, 4:23] = torch.linspace(0, 0.91, 19)
        for _ in range(8):
            p, q = slow(x, y)
            self.assertTrue(torch.equal(p[:4], p[4:]))
            self.assertTrue(torch.equal(q[:4, 4:], q[4:, 4:]))
            self.assertTrue((q[4:, 0] == 0).all())
            self.assertTrue((q[:4, 0] >= 8.2).all())
        with torch.no_grad():
            for i in range(0, 16, 4):
                self.assertTrue(torch.isfinite(objective(load(i), x, y, True)))


if __name__ == "__main__":
    unittest.main()

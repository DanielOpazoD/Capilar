"""Comprobaciones analíticas y de paridad desde MP4 con etiquetas fuera del lector."""

import unittest

import numpy as np
import torch
from auditar297 import warp
from lector298 import batch, show
from luz295 import describe, guard
from plano296 import A, flatten, signature
from red297 import estimate, perturb
from train294 import Net, augment, geometry


class Optics(unittest.TestCase):
    def setUp(self):
        self.x = np.zeros((2, 38, 92), dtype="f")
        self.nodes = self.x[:, :, 14:66].reshape(2, 38, 13, 4)
        self.nodes[:, :, :, 3] = 1

    def test_affine(self):
        rng = np.random.default_rng(903)
        # Deriva con dos gradientes y tres canales diferentes en cada ventana.
        coef = rng.normal(0, 0.15, (2, 38, 3, 3))
        self.nodes[:, :, :, :3] = A @ coef
        residual, fit = flatten(self.x)
        np.testing.assert_allclose(fit, coef, atol=1.0e-6)
        np.testing.assert_allclose(residual, 0, atol=1.0e-6)
        self.nodes[:, :3, :5, 1] += 0.3
        res = signature(self.x)
        np.testing.assert_array_equal(res["count"], 5)
        np.testing.assert_allclose(res["fall"], 0.3, atol=1.0e-6)

    def test_drift(self):
        raw = np.full((3, 39, 150, 4), 110.0, dtype="f")
        raw[..., 3] = 1.0
        t = np.arange(39) / 38
        raw[0, :, :, 0] *= 1 + 0.04 * t[:, None]
        raw[0, :, :, 1] *= 1 - 0.04 * t[:, None]
        raw[1, :, :, :3] *= 1 + 0.15 * t[:, None, None]
        raw[2, :, :135, 0] *= 1 + 0.04 * t[:, None]
        raw[2, :, :135, 1] *= 1 - 0.04 * t[:, None]
        np.testing.assert_array_equal(guard(describe(raw)), [True, False, False])

    def test_perturb(self):
        p = perturb(self.x)
        self.assertGreater(p[0, -1, 14], p[0, -1, 34])
        self.assertGreater(p[0, -1, 0], p[0, -1, 7])
        np.testing.assert_allclose(self.nodes[..., 0], 0)
        np.testing.assert_allclose(warp(self.x, 1.0), self.x)
        self.assertEqual(show(8.01), "≥8 s")
        self.assertEqual(show(7.9), "7,90 s")

    def test_invalid(self):
        a = {"profile": self.x}
        bad = np.zeros((2, 39, 150, 4))
        bad[0, 1, 1, 0] = np.nan
        with self.assertRaises(ValueError):
            batch(a, bad)
        self.x[0, 0, 3] = np.inf
        with self.assertRaises(ValueError):
            signature(self.x)

    def test_pairs(self):
        torch.set_num_threads(1)
        x = torch.tensor(self.x)
        u = torch.rand(1, 15).expand(2, 15)
        for weak in (False, True):
            for local in (False, True):
                z = augment(x, geometry(), u, weak, local)
                torch.testing.assert_close(z[0], z[1])
                outputs = Net().eval()(z)
                self.assertTrue(all(bool(torch.isfinite(q).all()) for q in outputs))

    def test_loaded(self):
        torch.set_num_threads(1)
        self.nodes[0, :6, :5, 1] = 0.45
        ips = range(8)
        q = estimate(self.x, ips)
        self.assertTrue(np.isfinite(q).all())
        np.testing.assert_allclose(q[:1], estimate(self.x[:1], ips), atol=2.0e-5)
        np.testing.assert_allclose(
            q, estimate(self.x[::-1].copy(), ips)[::-1], atol=2.0e-5
        )


if __name__ == "__main__":
    unittest.main()

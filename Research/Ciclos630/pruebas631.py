"""Invariancia de un eje, trazabilidad de los pesos y aislamiento de tomas."""

import unittest

import numpy as np
import torch

from inferir631 import predict
from red631 import spectral


class Proyecciones(unittest.TestCase):
    def test_direccion_y_limite(self):
        x = torch.zeros((1, 101, 99))
        x[0, :, 0] = torch.linspace(-1.0, -0.2, 101)
        x[0, :, 1] = 0.4 * x[0, :, 0]
        y = x.clone()
        drift = torch.linspace(0.0, 0.6, 101)
        y[0, :, 0] += drift
        y[0, :, 1] -= 1.28 * drift
        p, q = spectral(x), spectral(y)
        torch.testing.assert_close(p[:, :, 2:4], q[:, :, 2:4], atol=1e-6, rtol=1e-5)
        self.assertGreater(float((p[:, :, 0] - q[:, :, 0]).abs().max()), 0.1)
        self.assertTrue(torch.isfinite(spectral(torch.zeros_like(x))).all())

    def test_individual(self):
        rng = np.random.default_rng(631)
        z = rng.normal(0.0, 0.04, (4, 121, 21, 3)).astype("f")
        z[:, 20:, :13, 0] -= np.exp(-0.04 * np.arange(101))[None, :, None]
        q = np.ones(z.shape[:-1], dtype="f")
        pos = np.full((4, 121, 2), np.nan, dtype="f")
        z[1] = z[0]
        z[2, 22, 0, 0] = np.nan
        q[3, 2, 0] = np.nan
        g, v = predict(z, q, pos, compare=True)
        one, single = predict(z[:1], q[:1], pos[:1])
        np.testing.assert_array_equal(g["ok"], [True, True, False, False])
        self.assertNotIn("control", one)
        self.assertEqual(v.shape, (4, 101, 3))
        np.testing.assert_allclose(v[0], single[0], atol=2e-5)
        for k, a in one.items():
            np.testing.assert_allclose(g[k][:2], np.repeat(a, 2), atol=1e-4, rtol=1e-5)
        err = v[0].sum(1) - z[0, 20:, :13, 0].mean(1)
        self.assertAlmostEqual(float(np.abs(err).mean()), float(g["closure"][0]), 5)


if __name__ == "__main__":
    unittest.main()

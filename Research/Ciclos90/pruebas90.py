"""Casos analíticos de color y tiempo. Ninguno pertenece al banco de videos."""

import unittest
import numpy as np
from evidencia90 import spatial
from reglas90 import clocks, selection


def profile():
    rng = np.random.default_rng(118)
    light = rng.uniform(0.1, 0.4, (1, 1, 150, 3))
    return np.repeat(light, 39, 1)


def observe(lin):
    rgb = (1.055 * lin ** (1 / 2.4) - 0.055) * 255
    return spatial(np.concatenate([rgb, np.ones_like(rgb[..., :1])], 3))


class Tests(unittest.TestCase):
    def test_constant(self):
        x = observe(profile())
        self.assertLess(np.abs(x[:, :, 79]).max(), 1.0e-5)
        self.assertAlmostEqual(float(x[0, 0, 93]), 1.0)

    def test_field(self):
        light = profile()
        light[:, 1:] = (light[:, 1:] + 0.012) * [1.3, 0.8, 0.9] - 0.012
        x = observe(light)
        self.assertLess(np.abs(x[:, :, 79]).max(), 1.0e-5)
        self.assertGreater(np.abs(x[:, :, 65:71]).max(), 0.4)

    def test_glare(self):
        light = profile()
        light[:, 1:, :127] += 0.1
        x = observe(light)
        self.assertLess(np.abs(x[:, :, 95]).max(), 1.0e-5)
        self.assertGreater(x[:, :, 86].mean(), 1.0)

    def test_color(self):
        light = profile()
        light[:, 1:, :127, 1] += 0.06
        x = observe(light)
        self.assertLess(x[:, :, 95].mean(), -0.8)
        self.assertGreater(x[:, :, 79].mean(), 0.5)

    def test_gradient(self):
        from atlas80 import GRID

        light = profile()
        light[:, 1:, :127] += 0.05 * GRID[:, 0, None]
        x = observe(light)
        self.assertGreater(x[:, :, 81].mean(), 0.35)

    def test_clock(self):
        z = np.zeros((3, 12, 38))
        z[:, :, 16] = 99
        mean, mode, width, s = clocks(z)
        for t in (mean, mode):
            np.testing.assert_allclose(t, 4.5)
        self.assertTrue((width < 1.0e-10).all())

    def test_threshold(self):
        with self.assertRaises(ValueError):
            selection(
                np.array([6.0, -1]), np.array([6.0, -1]), [({}, np.array([6.0, 3.0]))]
            )

    def test_reject_invalid(self):
        light = profile()
        light[0, 1, 2, 0] = np.nan
        with self.assertRaises(AssertionError):
            observe(light)


if __name__ == "__main__":
    unittest.main()

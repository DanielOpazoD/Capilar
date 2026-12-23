"""Verificaciones de identidad y de límites. Solo requiere NumPy y Pesos399.json."""

import unittest

import numpy as np

from local399 import XY, extract, parameters


def blank(n):
    data = {
        name: np.zeros((n, 38, d))
        for name, d in (("g", 13), ("b", 13), ("ref", 15), ("x", 33), ("confidence", 4))
    }
    data["valid"] = np.ones(n, bool)
    return data


class ReferenceTests(unittest.TestCase):
    def test_shape_and_empty(self):
        self.assertEqual(parameters().shape, (13, 15))
        y = extract(blank(0))
        self.assertEqual(y.shape, (0, 38, 16))
        self.assertEqual(y.dtype, np.float32)

    def test_finite_and_shape(self):
        z = blank(1)
        z["ref"][0, 0, 0] = np.nan
        with self.assertRaisesRegex(ValueError, "ref"):
            extract(z)
        z["ref"] = np.zeros((1, 37, 15))
        with self.assertRaisesRegex(ValueError, "ref"):
            extract(z)
        z["valid"] = np.ones((1, 1), bool)
        with self.assertRaisesRegex(ValueError, "Máscara"):
            extract(z)

    def test_independent(self):
        z = blank(3)
        rng = np.random.default_rng(399)
        for name, a in z.items():
            if name != "valid":
                a[:] = rng.normal(size=a.shape)
        z["valid"][1] = False
        y = extract(z)
        np.testing.assert_array_equal(y[1], 0)
        for idx in [[2, 1, 0], [2], [0, 0]]:
            np.testing.assert_allclose(
                y[idx], extract({k: v[idx] for k, v in z.items()}), atol=1e-7
            )

    def test_nominal_direction(self):
        z = blank(2)
        z["g"] = np.random.default_rng(399).normal(size=z["g"].shape)
        z["b"] = 1.25 * z["g"]
        y = extract(z)
        np.testing.assert_allclose(y[:, :, :13] * 25, 1.065 * z["g"], rtol=2e-7)
        np.testing.assert_array_equal(y[:, :, 13:], 0)

    def test_tilt_sign(self):
        z = blank(2)
        z["b"][0, 10:] = XY[:, 0]
        z["b"][1, 10:] = -XY[:, 0]
        y = extract(z)
        self.assertGreater(y[0, 10, 13], 0)
        self.assertAlmostEqual(y[0, 10, 13], -y[1, 10, 13])
        np.testing.assert_allclose(y[:, :, 14], 0, atol=1e-7)
        # El gradiente cromático también contamina el indicador de inestabilidad.
        self.assertGreater(y[0, 10, 15], 0)
        np.testing.assert_array_equal(y[:, 11:, 15], 0)

    def test_registration(self):
        z = blank(2)
        z["x"][:, :, 30] = 2
        z["x"][1, :, [8, 17, 26]] = 1
        y = extract(z)
        np.testing.assert_array_equal(y[0, :, 15], 2)
        np.testing.assert_array_equal(y[1, :, 15], 0)

    def test_limit(self):
        z = blank(2)
        z["ref"][0, :, :6] = 1e5
        z["g"][1] = 1e5
        z["b"][1] = 1e5
        y = extract(z)
        self.assertTrue(np.isfinite(y).all())
        self.assertLessEqual(np.max(abs(y[0, :, :13])), 6 / 25 + 1e-7)
        self.assertGreater(np.max(abs(y[0, :, :13])), 0)
        np.testing.assert_array_equal(y[1, :, :13], 4)


if __name__ == "__main__":
    unittest.main()

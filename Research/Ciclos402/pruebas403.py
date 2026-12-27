"""Pruebas sintéticas para la medición de pendientes por región."""

import unittest

import numpy as np

from optica403 import CHANNELS, _fit, extract


def sample(n=1):
    q = np.zeros((n, 38, 4))
    q[:, :, 0] = 1
    q[:, :, 3] = 3
    gain = np.linspace(15, 9, 13)
    signal = (1 - np.arange(38) / 50)[:, None] * gain
    g = np.repeat(signal[None, :, :], n, axis=0)
    return {
        "valid": np.ones(n, bool),
        "confidence": q,
        "ref": np.zeros((n, 38, 15)),
        "g": g,
        "b": 1.25 * g,
        "noise": np.full(n, 0.6),
    }


class Optical(unittest.TestCase):
    def test_size(self):
        for n in [0, 1, 4]:
            f = extract(sample(n))
            self.assertEqual(f.shape, (n, 38, len(CHANNELS)))
            self.assertEqual(len(CHANNELS), 12)
            self.assertEqual(f.dtype, np.float32)
            self.assertTrue(np.isfinite(f).all())

    def test_validation(self):
        for key in ("g", "b", "ref", "confidence", "noise"):
            z = sample()
            z[key].flat[0] = np.nan
            with self.assertRaises(ValueError):
                extract(z)
            z = sample()
            z[key] = z[key][:0]
            with self.assertRaises(ValueError):
                extract(z)
        z = sample()
        z["noise"][0] = -1
        with self.assertRaises(ValueError):
            extract(z)

    def test_individuality(self):
        z = sample(4)
        z["seed"] = np.arange(4)
        z["T"] = np.full(4, np.nan)
        z["g"][1:] -= 5
        z["valid"][2] = False
        x = extract(z)
        np.testing.assert_array_equal(x[:1], extract(sample()))
        np.testing.assert_array_equal(x[2], 0)
        np.testing.assert_array_equal(
            x[::-1], extract({k: v[::-1] for k, v in z.items()})
        )

    def test_slope(self):
        y = (3 - np.arange(38) * 0.75)[None, :, None]
        w = np.ones_like(y)
        w[:, 17:19] = 0
        y[:, 17:19] = 2000
        for d in [-1, 1]:
            v, q = _fit(y, w, d)
            self.assertTrue((q > 0).any())
            np.testing.assert_allclose(v[q > 0], 3.0, atol=1e-10)
            np.testing.assert_array_equal(v[q == 0], 0)
            np.testing.assert_array_equal(v[:, 0 if d == -1 else -1], 0)

    def test_plateau(self):
        a = sample()
        stop = sample()
        for k in ("g", "b"):
            stop[k][:, 30:] = stop[k][:, 30:31]
        x = extract(a)[0, 30]
        y = extract(stop)[0, 30]
        self.assertGreater(x[0], 0.0)
        np.testing.assert_allclose(x[1], y[1])
        np.testing.assert_allclose(x[2], x[1], atol=1e-6)
        self.assertGreater(x[2], 0.0)
        self.assertLess(y[3], 0.0)
        np.testing.assert_allclose(y[[2, 4, 5, 6, 7, 9, 10, 11]], 0, atol=1e-6)
        self.assertGreater(x[9], 0.0)
        np.testing.assert_allclose(x[11], 0, atol=1e-6)

    def test_no_reference(self):
        z = sample()
        z["confidence"][:] = 0
        f = extract(z)[0]
        np.testing.assert_array_equal(f[:, :8], 0)
        self.assertGreater(f[30, 9], 0)

    def test_missing_witness(self):
        z = sample()
        z["confidence"][:, 31:] = 0
        f = extract(z)[0, 30]
        np.testing.assert_array_equal(f[:8], 0)
        self.assertGreater(f[9], 0.0)

    def test_common_color_shift(self):
        z = sample()
        x = extract(z)
        d = np.zeros((1, 38, 1))
        d[:, 10:] = np.linspace(0, 3, 28)[None, :, None]
        z["g"] += d
        z["b"] += 1.25 * d
        y = extract(z)
        self.assertGreater(float(abs(x[0, 30, 2] - y[0, 30, 2])), 0.01)
        np.testing.assert_allclose(x[:, :, 8:], y[:, :, 8:], atol=1e-6)

    def test_limited_future(self):
        z = sample()
        x = extract(z)
        z["g"][:, 36:] += 8
        y = extract(z)
        np.testing.assert_array_equal(x[:, :31], y[:, :31])
        self.assertFalse(np.array_equal(x[:, 31], y[:, 31]))

    def test_spatial_index(self):
        z = sample()
        for k in ("g", "b"):
            z[k][:, 30:, 5:] = z[k][:, 30:31, 5:]
        x = extract(z)[0, 30]
        self.assertGreater(x[6], 0.05)
        np.testing.assert_allclose(x[7], 0.0, atol=1e-6)
        self.assertGreater(x[10], 0)


if __name__ == "__main__":
    unittest.main()

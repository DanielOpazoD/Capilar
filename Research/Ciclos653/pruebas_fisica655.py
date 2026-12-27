"""Verificación analítica de contrastes, dimensiones y aislamiento por toma."""

import unittest

import numpy as np
from observacion576 import C, R

from fisica655 import FIELDS, WIDTH, extract


def sample():
    z = np.zeros((1, 121, 21, 3))
    q = np.zeros((1, 121, 21))
    pos = np.full((1, 121, 2), np.nan)
    curve = 10.0 ** (-np.arange(101) / 50)
    z[:, 20:, :13] = curve[:, None, None] * np.array([-0.7, -0.39, 1.2])
    return z, q, pos


class Physics(unittest.TestCase):
    def test_known_cross(self):
        x = extract(*sample())
        self.assertEqual(x.shape, (1, 58))
        self.assertEqual(len(set(FIELDS)), WIDTH)
        self.assertEqual(x[0, FIELDS.index("hasPose")], 0)
        self.assertEqual(x[0, FIELDS.index("valid")], 1)
        # La normalización por los primeros tres instantes desplaza unos 0,1 s.
        for k in range(0, 36, 6):
            self.assertAlmostEqual(x[0, k], 5.10, delta=0.03)
        self.assertLess(x[0, FIELDS.index("orthStep")], 1e-8)

    def test_affine_and_outlier(self):
        z, q, pos = sample()
        ref = extract(z, q, pos)
        points = np.vstack((C, R))
        pattern = points @ np.array([0.8, -0.3]) + 0.76
        lights = np.cos(np.arange(121)[:, None, None] / 6) * np.array([1, -0.5, 0.8])
        z += pattern[:, None] * lights
        z[:, 80:, 16] += [2, -3, 4]
        got = extract(z, q, pos)
        np.testing.assert_allclose(ref[:, :36], got[:, :36], atol=1e-10)
        self.assertGreater(got[0, FIELDS.index("ringDisagreement")], 0)

    def test_stalled_rotation(self):
        z, q, pos = sample()
        z[:, 55:, :13] = z[:, 54:55, :13]
        x = extract(z, q, pos)
        self.assertEqual(x[0, FIELDS.index("noise_cross")], 10.1)
        z[:, 75:, :13, 1] += 0.12
        self.assertGreater(extract(z, q, pos)[0, FIELDS.index("orthStep")], 0.09)

    def test_shapes_and_validity(self):
        z, q, pos = sample()
        with self.assertRaises(ValueError):
            extract(z[:, 1:], q, pos)
        a = extract(z[:0], q[:0], pos[:0])
        self.assertEqual(a.shape, (0, WIDTH))
        z[:] = 0
        x = extract(z, q, pos)
        self.assertTrue(np.isfinite(x).all())
        self.assertEqual(x[0, FIELDS.index("full_cross")], 10.1)
        z[0, 21, 1, 1] = np.inf
        self.assertFalse(extract(z, q, pos).any())

    def test_single_batched_and_no_mutation(self):
        rng = np.random.default_rng(655)
        args = [rng.normal(size=(130,) + x.shape[1:]) for x in sample()]
        old = [a.copy() for a in args]
        batch = extract(*args)
        for i in (0, 23, 129):
            one = extract(*[x[i : i + 1] for x in args])
            np.testing.assert_allclose(one, batch[i : i + 1], atol=1e-10)
        for a, b in zip(old, args, strict=True):
            np.testing.assert_array_equal(a, b)


if __name__ == "__main__":
    unittest.main()

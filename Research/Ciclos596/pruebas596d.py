"""Pruebas del dominio sintético. No se consultan las predicciones."""

import unittest

import numpy as np

from dominio596 import CASES, DUR, TIME, camera, family, response


class Grilla(unittest.TestCase):
    def test_contrato(self):
        for shift in (False, True):
            for seed in range(16):
                rows = family(seed, shift)
                self.assertEqual(tuple(r[0] for r in rows), CASES)
                for i, (_, d, level, z, q, pos) in enumerate(rows):
                    self.assertEqual(level.shape, (101,))
                    self.assertEqual(z.shape, (121, 21, 3))
                    self.assertEqual(q.shape, (121, 21))
                    self.assertEqual(pos.shape, (121, 2))
                    self.assertTrue(np.isfinite(z).all() and np.isfinite(q).all())
                    self.assertTrue(np.isfinite(pos).all() or np.isnan(pos).all())
                    self.assertEqual(level[0], 0)
                    self.assertTrue((np.diff(level) >= 0).all())
                    self.assertTrue((level <= 1).all())
                    self.assertEqual(i == 0, d > 0)
                    self.assertEqual(i == 0, level[80] >= 0.9)
                    if i == 0:
                        self.assertTrue(DUR[seed % 8] <= d < DUR[seed % 8 + 1])
                        t = np.interp(0.9, level, TIME[20:])
                        self.assertAlmostEqual(t, d, delta=0.01)
                    elif 2 <= i <= 5:
                        np.testing.assert_array_equal(level, 0)
                    elif i in (1, 6):
                        self.assertTrue(0.82 <= level[-1] < 0.9)
                    else:
                        self.assertGreaterEqual(level[-1], level[80])

    def test_reposo_igual(self):
        for seed in (17, 21, 32):
            rows = family(seed, True)
            for _, _, _, z, q, pos in rows[1:]:
                for a, b in zip((z, q, pos), rows[0][3:], strict=True):
                    np.testing.assert_array_equal(a[:20], b[:20])
                for a in (z, q):
                    np.testing.assert_allclose(np.median(a[:10], axis=0), 0, atol=1e-12)

    def test_no_anticipa_detencion(self):
        for seed in (0, 3, 11, 44):
            rows = family(seed)
            for stop in (1, 6):
                k = 20 + np.argmax(rows[0][2] > rows[stop][2])
                self.assertGreater(k, 21)
                for a, b in zip(rows[0][3:], rows[stop][3:], strict=True):
                    np.testing.assert_array_equal(a[:k], b[:k])
                self.assertGreater(np.max(abs(rows[0][3][k:] - rows[stop][3][k:])), 0)
                np.testing.assert_array_equal(rows[0][3][:, 13:], rows[stop][3][:, 13:])

    def test_canales(self):
        light = np.zeros((1, 121, 21, 3))
        levels = np.full_like(light, 100.0)
        light[:, 20:] = [25, 10, 50]
        noise = np.zeros((121, 21, 3))
        texture = np.zeros((121, 21))
        z, q = camera(levels, light, noise, texture, 0.1)
        np.testing.assert_allclose(
            z[0, 20, 0], 22 * np.log([125 / 110, 150 / 110, 1.1])
        )
        np.testing.assert_allclose(q[0, 20, 0], -22 * np.log(1.1))
        _, q2 = camera(levels + light, np.zeros_like(light), noise, texture, 0.1)
        self.assertLess(abs(q2[0, 20, 0]), 0.01)

    def test_anclaje_y_repetibilidad(self):
        for d in (1.0, 3.0, 6.0, 7.9, 8.0):
            arr = response(d, 1.1, 0.47)
            self.assertAlmostEqual(arr[20 + round(10 * d), 0], 0.9)
        for row1, row2 in zip(family(40), family(40), strict=True):
            for a, b in zip(row1, row2, strict=True):
                np.testing.assert_array_equal(a, b)


if __name__ == "__main__":
    unittest.main()

"""Pruebas de contrato físico sobre semillas fuera del experimento."""

import unittest

import numpy as np
from observacion576 import features

from fisica590 import CASES, XY, family, normals, rgb_exponent, sensor


class Optica590(unittest.TestCase):
    def test_curvas(self):
        for seed in range(38):
            for shift in (True, False):
                rows = family(seed, shift)
                self.assertEqual(tuple(r[0] for r in rows), CASES)
                for j, (_, d, frac, z, q, m, cross) in enumerate(rows):
                    self.assertEqual(z.shape, (121, 21, 3))
                    self.assertEqual(cross.shape, z.shape)
                    self.assertEqual(q.shape, (121, 21))
                    self.assertEqual(m.shape, (121, 2))
                    self.assertTrue(np.isfinite(z).all() and np.isfinite(cross).all())
                    self.assertTrue(np.isfinite(q).all())
                    self.assertEqual(np.isnan(m).all(), seed % 19 == 0)
                    self.assertEqual(frac.shape, (101,))
                    self.assertEqual(frac[0], 0.0)
                    self.assertTrue((np.diff(frac) >= 0.0).all())
                    self.assertTrue((frac <= 1.0).all())
                    self.assertEqual(frac[80] >= 0.9, j == 0)
                    if j == 0:
                        self.assertGreaterEqual(d, 1)
                        self.assertLessEqual(d, 8)
                        self.assertLess(frac[int(10 * d)], 0.9)
                        self.assertGreaterEqual(frac[int(10 * d) + 1], 0.9)
                    else:
                        self.assertEqual(d, 0.0)
                    if j in (1, 6):
                        self.assertLess(frac[-1], 0.9)

    def test_sin_etiqueta_en_reposo(self):
        # Ni z ni cross ni los sensores de apoyo distinguen las clases en reposo.
        for seed in (0, 7, 19, 23, 43, 811):
            case = family(seed)
            for j in (3, 4, 5, 6):
                for row in case[1:]:
                    np.testing.assert_array_equal(row[j][:20], case[0][j][:20])
            for row in case:
                self.assertTrue(np.isfinite(features(*row[3:6])).all())
                if row[0] != "llega":
                    self.assertFalse(np.array_equal(row[3], case[0][3]))
            # La parada coincide con el positivo hasta el primer instante divergente.
            index = 20 + np.flatnonzero(case[0][2] != case[1][2])[0]
            np.testing.assert_array_equal(case[0][3][:index], case[1][3][:index])

    def test_sin_especular(self):
        # Un haz idealmente cruzado cancela el reflejo, preserva la sombra
        # y conserva ruido y pendiente de la respuesta de cámara.
        a = np.ones((1, 121, 21, 3)) * 0.38
        s = np.zeros_like(a)
        gamma = 0.58
        color = np.array([-0.76, 0.48, -1.18])
        a[0, 20:, :13] *= np.exp(rgb_exponent(color) / (22 * gamma))
        z, q, cross = sensor(a, s, gamma, 0.0, 0.0)
        np.testing.assert_allclose(z, cross, atol=1e-12)
        np.testing.assert_allclose(z[0, 20, 6], color, atol=1e-12)
        self.assertEqual(abs(q).max(), 0.0)
        s[0, 21, 6] = 0.13
        noisy, q, cross = sensor(a, s, gamma, 0.0, 0.0)
        np.testing.assert_array_equal(cross, z)
        self.assertGreater(noisy[0, 21, 6, 2], cross[0, 21, 6, 2])
        self.assertLess(q[0, 21, 6], 0)
        self.assertEqual(np.sum(q < 0), 1)

    def test_geometria(self):
        n = normals(XY, np.array([1.2, 1.4, 1.1]))
        np.testing.assert_allclose(np.linalg.norm(n, axis=1), 1, atol=1e-12)
        np.testing.assert_allclose(n[6], [0, 0, 1])
        self.assertTrue((n[:, 2] > 0.0).all())
        self.assertLess(n[0, 1], 0)
        self.assertGreater(n[12, 1], 0)

    def test_repetibilidad(self):
        for r, t in zip(family(17), family(17)):
            for a, b in zip(r, t):
                np.testing.assert_array_equal(a, b)


if __name__ == "__main__":
    unittest.main()

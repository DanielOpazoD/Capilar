"""Evidencia unitaria de la huella espacial con familias dedicadas a pruebas de software."""

import unittest

import numpy as np
from desafio594 import family as alternative
from dominio596 import family as mobile
from fisica590 import family as optical
from observacion576 import C

from huella602 import WIDTH, huella


class Huella(unittest.TestCase):
    def test_entrada(self):
        z, q, pos = mobile(6079000)[0][3:6]
        with self.assertRaises(ValueError):
            huella(z[:-1], q, pos)
        with self.assertRaises(ValueError):
            huella(z, q[:, :20], pos)
        with self.assertRaises(ValueError):
            huella(z, q, pos[20:])
        with self.assertRaises(ValueError):
            huella(z, q * np.nan, pos)
        broken = z.copy()
        broken[107, 2, 1] = np.inf
        with self.assertRaises(ValueError):
            huella(broken, q, pos)

    def test_familias(self):
        for scene in (optical, mobile):
            for seed in range(6079000, 6079005):
                for row in scene(seed, shift=seed % 2 == 0):
                    x = huella(*row[3:6])
                    self.assertEqual(x.shape, (101, WIDTH))
                    self.assertEqual(x.dtype, np.float32)
                    self.assertTrue(np.isfinite(x).all() and np.max(abs(x)) <= 8)

    def test_copias(self):
        # Una ilusión que produce exactamente las observaciones de la
        # recuperación debe dar las mismas características.
        for seed in range(6079005, 6079010):
            a, _, _, b, *_ = alternative(seed)
            np.testing.assert_array_equal(huella(*a[3:6]), huella(*b[3:6]))

    def test_prefijos(self):
        z, q, pos = optical(6079010)[0][3:6]
        source = huella(z, q, pos)
        for t in (1, 2, 20, 80, 81, 100):
            u, v, theta = z.copy(), q.copy(), pos.copy()
            u[20 + t :, :4, 0] += 2
            v[20 + t :, 14:] += 1
            theta[20 + t :] = np.nan
            changed = huella(u, v, theta)
            np.testing.assert_array_equal(source[:t], changed[:t])
            self.assertFalse(np.array_equal(source[t:], changed[t:]))

    def test_cambio_de_referencia(self):
        z, q, pos = mobile(6079011)[0][3:6]
        z0, q0, p0 = z.copy(), q.copy(), pos.copy()
        a = huella(z, q, pos)
        for r, s in ((z, z0), (q, q0), (pos, p0)):
            np.testing.assert_array_equal(r, s)
        # Cambios de albedo constantes por zona y ajustes globales
        # variables después de la retirada se cancelan.
        wave = np.zeros((121, 1))
        wave[20:, 0] = np.sin(np.arange(101) / 6)
        b = huella(
            z + z[:1] + wave[..., None] * [0.18, -0.24, 0.31],
            q + q[:1] + wave * 0.4,
            pos + 0.72,
        )
        np.testing.assert_allclose(a, b, atol=0.00001)

    def test_sin_giroscopio(self):
        z, q, pos = optical(6079012)[0][3:6]
        empty = huella(z, q, np.full_like(pos, np.nan))
        self.assertTrue(np.isfinite(empty).all())
        np.testing.assert_array_equal(empty[:, 27:31], 0)
        rest = huella(z, q, np.zeros_like(pos))
        np.testing.assert_array_equal(rest[:, 30], 1)
        np.testing.assert_array_equal(empty[:, :27], rest[:, :27])

    def test_pendiente_y_curvatura(self):
        z = np.zeros((121, 21, 3))
        q = np.zeros((121, 21))
        p = np.zeros((121, 2))
        z[20:, :13, 0] = 1.0
        level = huella(z, q, p)
        np.testing.assert_allclose(level[:, 4:23], 0, atol=1e-6)
        z[21:, :13, 0] += 0.5 * C[:, 0]
        slope = huella(z, q, p)
        np.testing.assert_allclose(slope[4:, 10], 1.5, atol=1e-6)
        np.testing.assert_allclose(slope[4:, 11:16], 0, atol=1e-6)
        z[21:, :13, 0] += 0.1 * (C[:, 0] ** 2 - C[:, 1] ** 2)
        curved = huella(z, q, p)
        np.testing.assert_allclose(curved[4:, 13], 0.2, atol=1e-6)
        np.testing.assert_allclose(curved[4:, 15], 0, atol=1e-6)
        self.assertGreater(curved[-1, 17], 0)

    def test_dilucion_de_textura(self):
        z = np.zeros((121, 21, 3))
        q = np.zeros((121, 21))
        p = np.zeros((121, 2))
        # Si el aumento de log G diluye por igual log CV, el contraste
        # relativo cae pero su amplitud absoluta no varía.
        z[20:, :13, 2] = 0.2 + 0.25 * C[:, 0]
        q[20:, :13] = -z[20:, :13, 2]
        h = huella(z, q, p)
        np.testing.assert_allclose(h[:, 22], 0, atol=1e-6)
        self.assertLess(np.max(h[:, 21]), -0.9)
        self.assertGreater(np.min(huella(z, q * 0, p)[:, 22]), 0.19)


if __name__ == "__main__":
    unittest.main()

import unittest

import numpy as np

from banco590 import pack
from decision593 import candidate, decisions, direction
from espectro592 import physical
from fisica590 import family
from optica590 import observe


class Metodos(unittest.TestCase):
    def test_referencia(self):
        _, _, _, z, q, pos, _ = family(42)[0]
        self.assertTrue(
            np.array_equal(observe(z, q, pos), observe(z, q, pos, partial=True))
        )
        mask = [4, 9, 12]
        z[:, mask] = np.nan
        q[:, mask] = np.nan
        with self.assertRaises(ValueError):
            observe(z, q, pos)
        a = observe(z, q, pos, partial=True)
        self.assertTrue(np.isfinite(a).all())
        with self.assertRaises(ValueError):
            z[70, 0] = np.nan
            observe(z, q, pos, partial=True)

    def test_parcial_sin_centro(self):
        _, _, _, z, q, pos, _ = family(1)[0]
        z[:, 6] = np.nan
        q[:, 6] = np.nan
        with self.assertRaises(ValueError):
            observe(z, q, pos, partial=True)

    def test_aislamiento(self):
        a = pack((5915001, "desarrollo"))[0]
        b = a.copy()
        b[:, :, 20:] = np.nan
        p = np.random.default_rng(592).random((8, 4, 4, 13))
        u = candidate(a, p)
        p[:, 3] = np.nan
        w = candidate(b, p)
        for k in u:
            np.testing.assert_array_equal(u[k], w[k])

    def test_sin_evidencia(self):
        a = np.zeros((2, 101, 24))
        p = np.ones((2, 4, 4, 13))
        c = candidate(a, p)
        d = decisions(c, np.array([1.0, np.nan]), -100)
        for name in ("expansion", "revision", "union"):
            self.assertTrue(np.isnan(d[name]).all())

    def test_deriva(self):
        s = np.zeros((2, 101, 24))
        s[:, :, 7] = -1
        s[1, 70:, 8] = 0.2
        d = direction(s)
        self.assertLess(d[0], 1e-8)
        self.assertGreater(d[1], 1)

    def test_copia(self):
        x = pack((5930001, "externo"))[0]
        for v in physical(x).values():
            self.assertAlmostEqual(v[0], v[3])


if __name__ == "__main__":
    unittest.main()

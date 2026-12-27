"""Contrato del simulador de dos luces frente al lector congelado."""

import unittest

import numpy as np
from desafio594 import family as other
from fisica590 import family
from observacion576 import features

from profesor596 import CODE, WEIGHTS, _decode, active

SEED = 6028000


class Profesor(unittest.TestCase):
    def test_formato_y_medidas_pasivas(self):
        for source in (family, other):
            cases = source(SEED)
            x, b = active(SEED, cases)
            self.assertEqual(x.shape, (8, 101, 12))
            self.assertEqual(b.shape, (8, 101, 4))
            for a in (x, b):
                self.assertEqual(a.dtype, np.float32)
                self.assertTrue(np.isfinite(a).all())
            self.assertTrue(np.isin(x[:, :, 9:], [0, 1]).all())
            f = np.stack([features(*a[3:6]) for a in cases])
            np.testing.assert_array_equal(x[:, :, 0], -f[:, :, 55] / 22)
            np.testing.assert_array_equal(x[:, :, 3], f[:, :, 23] / 22)
            np.testing.assert_array_equal(x[:, :, 6], f[:, :, 51] / 22)
            np.testing.assert_array_equal(x[:, :, 9], f[:, :, 39])

    def test_independencia_de_nombres_tiempos_orden_y_contrafactual(self):
        cases = family(SEED)
        ids = [2, 5, 6, 3, 1, 0, 4, 7]
        changed = [("sin nombre", None, *cases[i][2:6], np.nan) for i in ids]
        for before, after in zip(
            active(SEED, cases), active(SEED, changed), strict=True
        ):
            np.testing.assert_array_equal(before[ids], after)

    def test_misma_senal_distinta_causa(self):
        cases = other(SEED)
        x, b = active(SEED, cases)
        # Las observaciones pasivas idénticas no revelan la causa latente.
        np.testing.assert_array_equal(x[0][:, [0, 3, 6, 9]], x[3][:, [0, 3, 6, 9]])
        self.assertFalse(np.array_equal(x[0, :, 1:3], x[3, :, 1:3]))
        self.assertFalse(np.array_equal(b[0], b[3]))
        cases[3] = (*cases[3][:2], cases[0][2], *cases[3][3:])
        for v in active(SEED, cases):
            np.testing.assert_array_equal(v[0], v[3])

    def test_demodulacion_y_saturacion(self):
        np.testing.assert_array_equal(WEIGHTS @ CODE.T, np.eye(2))
        np.testing.assert_array_equal(WEIGHTS @ np.arange(8), 0)
        np.testing.assert_array_equal(WEIGHTS.sum(1), 0)
        inc = np.full((8, 121, 4, 2, 2), 30.0)
        inc[:, 20:, 0, 0, 1] *= np.exp(0.04)
        inc[:, 20:, 0, 1, 0] *= np.exp(-0.025)
        ok = np.ones((8, 121), bool)
        ok[1, 1] = False
        ok[2, 25] = False
        x, b = _decode(inc, ok, np.zeros((8, 101, 60)))
        np.testing.assert_allclose(x[0, 0, 1:3], [0.04, 0.025])
        np.testing.assert_allclose(b[0, 0], [0.02, -0.0125, 0, 0])
        self.assertTrue(x[0, :, 10:].all())
        self.assertFalse(x[1, :, 10:].any())
        self.assertFalse(x[2, 5, 10:].any())
        self.assertTrue(x[2, 6:, 10:].all())

    def test_rechazo_de_curvas_invalidas(self):
        cases = other(SEED)
        for v in (np.nan, -0.01, 1.01):
            cases[1][2][22] = v
            with self.assertRaises(ValueError):
                active(SEED, cases)

    def test_lector_publicado(self):
        from lector588 import read

        x, b = active(SEED, family(SEED))
        out = read(np.arange(101) / 10, x[0], b[0])
        self.assertEqual(out["version"], "588B")
        self.assertIsNotNone(out["candidatoT90"])
        self.assertLess(abs(out["candidatoT90"] - family(SEED)[0][1]), 0.5)


if __name__ == "__main__":
    unittest.main()

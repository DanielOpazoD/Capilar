"""Etiquetas de trayectoria a 30 Hz, incluidos controles y rebotes."""

import unittest
import numpy as np

from trayectorias150 import labels, SECONDS


class Trayectorias(unittest.TestCase):
    def test_sin_blanqueamiento(self):
        d = np.zeros((1, len(SECONDS)))
        out = labels(d, np.array([False]), np.array([np.nan]))
        self.assertTrue(np.isnan(out["recovery"]).all())
        self.assertTrue(np.isnan(out["firstFrame90"]).all())

    def test_control_al_borde(self):
        d = np.maximum(0.1002, 1 - SECONDS)
        out = labels(d[None], np.array([True]), np.array([np.nan]))
        self.assertFalse(np.isnan(out["recovery"]).any())
        self.assertTrue(np.isnan(out["firstFrame90"]).all())
        self.assertLess(out["recovery"].max(), 0.90)

    def test_rebote_y_retorno(self):
        d = np.maximum(-0.08, 1 - SECONDS / 2)
        d[-30:] = 0.08
        out = labels(d[None], np.array([True]), np.array([1.8]))
        self.assertEqual(out["firstFrame90"][0], 1.8)
        self.assertEqual(out["firstFrame95"][0], 1.9)
        self.assertEqual(out["firstFrame100"][0], 2.0)
        self.assertGreater(out["recovery"].max(), 1.0)
        self.assertLess(out["recovery"][0, -1], 1.0)

    def test_cruce_sin_100_por_ciento(self):
        d = 10 ** (-SECONDS / 3.01)
        out = labels(d[None], np.array([True]), np.array([3.01]))
        self.assertEqual(out["firstFrame90"][0], 91 / 30)
        self.assertTrue(np.isnan(out["firstFrame100"][0]))

    def test_etiqueta_incompatible(self):
        d = 10 ** (-SECONDS / 2)
        with self.assertRaises(AssertionError):
            labels(d[None], np.array([True]), np.array([2.8]))


if __name__ == "__main__":
    unittest.main()

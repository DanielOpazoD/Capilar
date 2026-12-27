"""Comprobaciones del cálculo temporal sobre señales conocidas."""

import unittest

import numpy as np

from resolucion138 import crossing, stats


class Resolucion(unittest.TestCase):
    def setUp(self):
        self.times = np.arange(0.5, 1.26, 0.25)

    def test_muestra_exacta_y_rebote(self):
        d = np.array([0.3, 0.10, 0.15, 0.05])
        np.testing.assert_allclose(crossing(self.times, d), [0.75, 0.75])

    def test_redondeo_del_archivo(self):
        d = np.array([0.2, 0.10, 0.08, 0.06])
        original = crossing(self.times, d)
        almacenado = crossing(self.times, d.astype("f").astype(float))
        self.assertEqual(original[0], 0.75)
        self.assertEqual(almacenado[0] - original[0], 0.25)

    def test_cruce_lineal(self):
        d = np.array([0.25, 0.15, 0.05, 0.04])
        np.testing.assert_allclose(crossing(self.times, d), [1.0, 0.875])

    def test_control(self):
        d = np.array([1.0, 0.40, 0.105, 0.105])
        self.assertIsNone(crossing(self.times, d))

    def test_primera_muestra_tardia(self):
        # Sin una muestra previa no es posible interpolar el primer cruce.
        d = np.array([0.08, 0.06, 0.04, 0.02])
        with self.assertRaises(AssertionError):
            crossing(self.times, d)

    def test_limite_estricto(self):
        report = stats([-0.5, 0.5, -0.125, 0.125])
        self.assertEqual(report["fuera_de_0_5_s"], 2)
        self.assertEqual(report["sesgo_s"], 0)
        self.assertEqual(report["absoluto_medio_s"], 0.3125)


if __name__ == "__main__":
    unittest.main()

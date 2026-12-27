"""Pruebas de la convención temporal con matrices artificiales."""

import unittest
import numpy as np
from adelantos import observation, summarize, CLOSE125


class Pruebas(unittest.TestCase):
    def setUp(self):
        self.x = np.zeros((75, 66))
        self.y = self.x.copy()
        self.origin = 3.0

    def test_limite_derecho_excluido(self):
        self.y[1:, 0] = 1
        q = observation(self.x, self.y, self.origin + CLOSE125[1], self.origin)
        self.assertTrue(q["prematureDense"])
        self.assertFalse(q["prematureOld"])
        self.assertEqual(q["preMax"], 1.0)
        self.assertEqual(q["postDense"], q["postOld"])

    def test_par_indistinguible(self):
        q = observation(self.x, self.y, np.inf, self.origin)
        self.assertEqual(q["dense"], np.inf)
        self.assertFalse(q["prematureDense"])
        self.assertFalse(q["prematureOld"])
        self.y[-1, 0] = 1
        q = observation(self.x, self.y, np.inf, self.origin)
        self.assertTrue(q["prematureOld"] and q["prematureDense"])

    def test_ventana_intermedia(self):
        self.y[1:, 2] = 0.01
        q = observation(self.x, self.y, self.origin + CLOSE125[1] - 0.01, self.origin)
        self.assertFalse(q["prematureDense"])
        self.assertEqual(q["old"] - q["dense"], 0.125)
        mid = dict(q, target=q["dense"], missing=False, aligned=True)
        missed = dict(missing=True, aligned=False)
        other = dict(missing=False, aligned=False)
        z = summarize([mid, missed, other], "perfusion")
        self.assertEqual(z["aligned"], 1)
        self.assertEqual(z["missing"], 1)
        self.assertEqual(z["differentOrigins"], 1)
        self.assertEqual(z["atT90"]["0"]["postPixel125"], 1)
        self.assertEqual(z["atT90"]["0"]["postPixel250"], 0)
        self.assertEqual(z["atT90"]["0.25"]["postPixel250"], 1)

    def test_solo_intermedia(self):
        self.y[1, 5] = 0.001
        q = observation(self.x, self.y, self.origin, self.origin)
        self.assertEqual(q["dense"], self.origin + 0.75)
        self.assertEqual(q["old"], np.inf)
        self.assertEqual(
            observation(self.x, self.y, self.origin, self.origin, 0.01)["dense"], np.inf
        )

    def test_primera_observacion_con_origen(self):
        self.y[0, 7] = 1.0
        q = observation(self.x, self.y, self.origin + 0.60, self.origin)
        self.assertEqual(q["dense"], self.origin + 0.625)
        self.assertEqual(q["old"], q["dense"])
        self.assertFalse(q["prematureOld"])


if __name__ == "__main__":
    unittest.main()

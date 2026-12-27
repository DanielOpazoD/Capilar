"""Pruebas en entradas parciales y constancias de las series recortadas."""

import json
import unittest

import numpy as np

from cortos381 import inspect, refine
from evaluar381 import HERE, WINDOWS, signature, window


class Recortes(unittest.TestCase):
    @staticmethod
    def scene():
        u = np.arange(91) / 30
        x = np.zeros((len(u), 80, 48, 3), np.uint8)
        x[31:, 15:50, 10:28] = 100
        return u, x

    def test_nativo(self):
        t, x = self.scene()
        found = refine(t, x, 1.09)
        self.assertIsNotNone(found)
        self.assertEqual(found, (1.0, 31 / 30))

    def test_uniforme(self):
        u, a = self.scene()
        a.fill(3)
        a[31:] += 24
        self.assertIsNone(refine(u, a, 1))
        self.assertIsNone(inspect(u, a)["t90_s"])

    def test_diferencia_secuencias(self):
        t, x = self.scene()
        y = x.copy()
        y[t > 2.45] = 230
        a, b = window(t, x, 0, "breve")
        c, d = window(t, y, 0, "breve")
        np.testing.assert_array_equal(a, c)
        np.testing.assert_array_equal(b, d)
        self.assertEqual(inspect(a, b), inspect(c, d))

    def test_tiempo(self):
        t, x = self.scene()
        t[5] = t[4]
        with self.assertRaises(ValueError):
            inspect(t, x)
        t[5] = np.nan
        with self.assertRaises(ValueError):
            inspect(t, x)
        self.assertIsNone(inspect(t[:4], x[:4])["retirada_s"])

    def test_hueco(self):
        t, x = self.scene()
        t[20:] += 0.10
        self.assertEqual(inspect(t, x)["estado"], "cuadros ausentes")

    def test_cadencia(self):
        d = json.loads((HERE / "Variacion381.json").read_text())
        self.assertEqual(d["huella"], signature())
        for k in ("nativa", "mitad"):
            self.assertEqual(d[k]["n"], 220)
            self.assertLessEqual(d["comunes"], d[k]["propuestas"])
            self.assertEqual(d[k]["t90_emitidos"], 0)

    def test_informe(self):
        data = json.loads((HERE / "Resumen381.json").read_text())
        self.assertEqual(signature(), data["huella"])
        for name, count, hands in [("desarrollo", 200, 30), ("comparacion", 220, 110)]:
            part = data[name]
            self.assertEqual((part["videos"], part["manos"]), (count, hands))
            self.assertEqual(set(part["detalle"]), set(WINDOWS))
            for k, r in part["detalle"].items():
                self.assertEqual(r["n"], count)
                self.assertEqual(r["t90_emitidos"], 0)
                self.assertEqual(sum(r["estados"].values()), count)
                self.assertLessEqual(r["aciertos_100ms"], r["propuestas"])
                self.assertLessEqual(r["apoyos"], r["visibles"])
                if k in ("entrada", "posterior"):
                    self.assertEqual(r["con_retirada"], 0)
                    self.assertEqual(r["falsas_retiradas"], r["propuestas"])
                else:
                    self.assertEqual(r["con_retirada"], count)


if __name__ == "__main__":
    unittest.main()

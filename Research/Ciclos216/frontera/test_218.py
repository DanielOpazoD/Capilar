"""Controles artificiales del diagnóstico y la comparación entre manos."""

from unittest import TestCase

import numpy as np

from indicador218 import compare, evaluar
from resultados218 import auc, contrast, lost


def bgr(red=170):
    return np.full((16, 16, 3), (70, 110, red), dtype=np.uint8)


class Indicador(TestCase):
    def test_imagen_constante(self):
        fixed = evaluar([bgr()] * 65, 8)
        self.assertEqual(
            fixed,
            {"score": 1.0, "alert": True, "counts": [[64, 64], [63, 63], [61, 61]]},
        )

    def test_cambio_sostenido(self):
        q = evaluar([bgr(150 + 10 * (i % 5)) for i in range(65)], 8)
        self.assertEqual(q["score"], 0.0)
        self.assertFalse(q["alert"])

    def test_solo_ultimos_ocho_segundos(self):
        self.assertEqual(
            evaluar([bgr()] * 65, 8), evaluar([bgr(125)] * 80 + [bgr()] * 65, 8)
        )

    def test_cadencia_completa(self):
        self.assertEqual(evaluar([bgr()] * 241, 30), evaluar([bgr()] * 65, 8))

    def test_apoyo_minimo(self):
        mask = np.ones((16, 16), bool)
        a = np.zeros((16, 16, 2), np.uint8)
        for pixels, levels, retained in ((15, 2, 1), (16, 1, 1), (16, 2, 0)):
            b = a.copy()
            b.reshape(-1, 2)[:pixels, 1] = levels
            self.assertEqual(compare((mask, a), (mask, b)), (retained, 1))

    def test_indeterminado(self):
        self.assertEqual(evaluar([bgr()] * 64, 8)["reason"], "duración")
        self.assertEqual(evaluar([bgr(90)] * 65, 8)["reason"], "sin bloques")
        self.assertEqual(evaluar([bgr()] * 65, 5)["reason"], "cadencia")


class Contraste(TestCase):
    def test_igualdad_hasta_el_corte(self):
        s = {
            "T": 1.01,
            "k0": 120,
            "copies": {"x": {"first": {"01": 130, "02": 140, "03": 151}}},
        }
        self.assertTrue(lost(s, "x", 0))
        self.assertFalse(lost(s, "x", 125))
        s["copies"]["x"]["first"]["03"] = None
        self.assertTrue(lost(s, "x", None))

    def test_empates_y_copias(self):
        weights = np.array([[1, 1], [2, 0], [0, 2]])
        result = auc([(0, 0.9), (0, 0.5)], [(1, 0.5), (1, 0.2)], weights)
        self.assertEqual(result["area"], 0.875)
        self.assertEqual(result["validResamples"], 1)
        self.assertEqual(result["p025"], result["p975"])

    def test_sin_perdidas_no_hay_area(self):
        result = contrast([(0, 0.2, False), (1, None, True)], np.ones((1, 2)))
        self.assertEqual(result["missing"], 1)
        self.assertIsNone(result["auc"])
        self.assertIsNone(result["sensitivity"])

"""Proteger el recuento de retiradas, los límites y la separación por pares."""

import unittest

import numpy as np

from balance643 import stats
from comprobar643 import selection
from parejas643 import rank


class Tests(unittest.TestCase):
    def test_mae(self):
        x = {
            "t": np.array([7.5, 6.0, 5.0, 1.0, np.nan, np.nan]),
            "prev": np.array([7.8, np.nan, 5.0, np.nan, 1.0, np.nan]),
            "pred": np.array([7.0, 5.9, np.nan, 1.0, np.nan, 7.0]),
            "case": np.array(["llega"] * 4 + ["mixta", "pendiente"]),
        }
        v = stats("total", x, "A", "A")
        self.assertEqual(v["aciertos"], 2)
        self.assertEqual(v["cifras"], 3)
        self.assertEqual(v["aciertos_nuevas"], 2)
        self.assertEqual(v["aciertos_retirados"], 1)
        self.assertEqual(v["comunes"], 1)
        self.assertEqual(v["mae_comunes_s"], 0.5)
        self.assertEqual(v["fp_nuevos"], 0)
        self.assertEqual(v["anticipaciones_nuevas"], 1)
        self.assertEqual(stats("6-8", x, "A", "A")["llegadas"], 2)
        self.assertEqual(stats("7.5-8", x, "A", "A")["aciertos"], 0)

    def test_strata(self):
        batch = np.full((2048, 4), np.nan)
        batch[512:650, 1] = 5.0
        with_time = np.isfinite(batch).any(1)
        take = selection(batch)
        self.assertTrue(take[with_time].all())
        self.assertEqual(set(np.flatnonzero(take & ~with_time) % 8), set(range(8)))

    def test_ranking(self):
        self.assertEqual(rank(np.array([0, 1, 2, 4]), np.array([0, 1, 1, 3])), 75.0)
        with self.assertRaises(ValueError):
            rank(np.array([np.nan]), np.array([0]))
        self.assertIsNone(rank(np.array([]), np.array([])))


if __name__ == "__main__":
    unittest.main()

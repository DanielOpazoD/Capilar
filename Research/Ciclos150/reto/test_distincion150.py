"""Comprobar el tratamiento de ventanas, prefijos y parejas incompletas."""

import json
import unittest
from unittest.mock import patch

import numpy as np

from distincion150 import paired, summarize


class Distincion(unittest.TestCase):
    def setUp(self):
        self.good = dict(key="a", paired82="b", arm90="limpio", seed=1, start=3, T=7, fps=30)
        self.stop = dict(self.good, key="b", paired82="a", T=None)
        self.audit = dict(
            seed=1,
            protectedFrames={"perfusion": 255},
            firstDifference={"perfusion": [300]},
        )
        self.a = np.zeros((38, 13, 3))
        self.b = np.zeros_like(self.a)

    def pair(self, other=3):
        second = (other, self.b) if other is not None else (None, None)
        with patch("distincion150.sample", side_effect=[(3, self.a), second]):
            return paired(self.good, self.stop, self.audit)

    def test_tiempo_disponible(self):
        self.b[26, 0, 0] = 1
        pair = self.pair()
        self.assertEqual(pair["firstFrameMinusT90"], 0)
        self.assertEqual(pair["firstWindowMinusT90"], 0.125)
        self.assertFalse(pair["prefixDifferent"])
        self.assertEqual(pair["meanAbsRGBPostT90"], 0)

    def test_prefijo_retroactivo(self):
        self.b[1, 0, 1] = 2
        self.b[30, 0, 1] = 1
        pair = self.pair()
        self.assertTrue(pair["prefixDifferent"])
        self.assertEqual(pair["firstWindowMinusT90"], 1.125)
        self.assertGreater(pair["meanAbsRGBPostT90"], 0)

    def test_sin_separacion(self):
        self.audit["firstDifference"]["perfusion"] = [391]
        pairs = summarize([self.pair()])
        self.assertEqual(pairs["frameSeconds"]["neverDifferent"], 1)
        self.assertEqual(pairs["windowSeconds"]["neverDifferent"], 1)
        json.dumps(pairs, allow_nan=False)

    def test_excluir_sin_perder_denominador(self):
        summary = summarize([self.pair(None), self.pair(2.9), self.pair()])
        self.assertEqual(summary["pairs"], 3)
        self.assertEqual(summary["missingProfile"], 1)
        self.assertEqual(summary["differentOrigins"], 1)
        self.assertEqual(summary["aligned"], 1)


if __name__ == "__main__":
    unittest.main()

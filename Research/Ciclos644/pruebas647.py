"""Pruebas de la estimación aislada y su contrato de entradas."""

import json
import unittest

import numpy as np

from entrenar647 import SERIES, bank_data
from fusion647 import KEYS, WEIGHTS, compute, design


class Fusion(unittest.TestCase):
    def setUp(self):
        d, h, g, f, k = (
            {name: np.ones(4) for name in fields.split()} for fields in KEYS
        )
        k["ok"] = np.ones(4, dtype=bool)
        d["valid"] = k["ok"].copy()
        self.args = (f, g, h, d, k, np.ones((4, 49)))

    def test_split(self):
        self.assertEqual(json.loads(WEIGHTS.read_bytes())["banks"], SERIES)
        self.assertEqual({s[:4] for s in SERIES}, {"e642", "f642"})
        for section in ("g643", "h643", "e649", "f649", "g650", "h650"):
            with self.assertRaises(ValueError):
                bank_data(section + "base")

    def test_health(self):
        *_, d, k, s = self.args
        k["gap"][1] = np.nan
        k["ok"][0] = False
        s[2, 1] = np.inf
        d["valid"][3] = False
        result = compute(*self.args)
        self.assertFalse(result["valid"].any())
        self.assertTrue(np.isnan(result["t"]).all())

    def test_excluded(self):
        *_, k, s = self.args
        before = compute(*self.args)
        for name in ("controlScore", "pairedSingle", "id", "truth", "phaseReference"):
            k[name] = np.full(4, 99999.0)
        for name, value in compute(*self.args).items():
            np.testing.assert_array_equal(value, before[name])

    def test_invalid(self):
        *_, k, s = self.args
        k["pair"] = k["pair"][:1]
        with self.assertRaises(ValueError):
            design(*self.args)


if __name__ == "__main__":
    unittest.main()

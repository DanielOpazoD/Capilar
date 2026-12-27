"""Regresiones portátiles sobre descriptores, sin abrir ningún banco de examen."""

import json
import unittest
from unittest.mock import patch

import decision628
import numpy as np

import selector630 as sel

# Cuatro casos sintéticos del desarrollo 629. Características redondeadas de
# una cifra retenida, una rescatada, una vetada y una abstención persistente.
REFERENCE_A = {
    "b": [3.6581029, np.nan, 7.6253621, np.nan],
    "clock": [3.6581029, 7.1917644, 7.6253621, 2.9625472],
    "before": [3.6581029, 7.1917644, 7.6253621, 2.9625472],
    "rank": [2.3614977, 3.7243972, -0.7814726, -0.7148266],
    "t": [3.7878777, 6.9654812, 7.5101297, 2.7399332],
    "s": [0.97666, 0.4600153, 0.7022391, 0.4001156],
    "v": [True, True, True, True],
    "score": [2.9335678, 6.4446368, -0.2621593, -1.2746755],
    "mixed": [-3.2118175, -6.5329261, 0.1111608, 0.5711984],
    "amp": [0.760467, 1.4522508, 1.0628084, 2.2031758],
    "oldTime": [3.5685356, 7.1954479, 7.5213985, 3.5578377],
    "sd": [0.0728298, 0.024561, 0.1214932, 0.1166143],
    "est": [3.6101677, 7.2025523, 7.6858253, 3.113374],
    "minSupport": [4.5553594, 5.5613136, -10.295269, -10.5666523],
    "support": [5.1386194, 9.3929338, -7.6379809, -4.6603189],
    "oldResidual": [0.0257361, 0.035902, 0.0717291, 0.0902603],
    "predResidual": [0.008659, 0.0379952, 0.112385, 0.0626364],
    "prior": [-0.0305765, 0.0398691, 0.0369846, 0.0330688],
    "spread": [0.6749346, 4.6923795, 3.3849235, 4.4420171],
    "shift": [0.0204676, 0.0350329, 0.1519543, 0.0628321],
    "motion": [0.0111046, 0.293098, 0.018311, 0.0814908],
    "scale": [0.1494578, 0.1167197, 0.1812084, 0.1338081],
    "oldMixed": [-5.1271033, -8.7047796, 6.2989521, 2.2047968],
}
REFERENCE_F = {
    "ok": [True, True, True, True],
    "t": [3.7702534, 7.2370734, 7.4998202, 3.0273666],
    "dt": [0.1325434, 0.0127812, 0.0441217, 0.038476],
    "scale": [0.1526664, 0.1374281, 0.1554515, 0.1895033],
    "score": [4.6408601, 5.2201858, 2.3368685, 1.6605215],
    "worst": [3.2376564, 4.2192335, 1.2126406, 0.8475596],
    "spread": [1.5427027, 0.7218806, 1.0210932, 0.677435],
    "tissue": [4.9841518, 7.6846671, 4.7311277, 1.5946347],
    "mixed": [-4.6323705, -4.6776471, -2.3079164, -2.1992955],
    "late": [-11.5484686, -7.0424957, -5.295702, -6.3554306],
    "adaptive": [-1.3268677, -2.5057604, -1.6489573, 1.0805346],
    "rest": [0.0074593, 0.0335855, 0.0366992, 0.0162867],
    "phaseDev": [0.0035425, 0.0041088, 0.0056169, 0.0047948],
    "first": [-0.4374772, -0.9181571, -0.6778047, -1.3035789],
    "end": [-0.0085465, -0.0353074, -0.0328026, -0.0458257],
    "remain": [0.0191358, 0.038273, 0.0479777, 0.0350712],
    "strength": [0.0004643, 0.0412367, 0.0445152, 0.0365061],
    "tissueU": [0.0113979, 0.0038054, 0.0050957, 0.0124084],
    "envU": [0.0132812, 0.0035674, 0.0053839, 0.0157731],
    "camU": [0.0025617, 0.0013202, 0.0015061, 0.0115751],
    "mismatch": [0.0092133, 0.0054072, 0.0083654, 0.0351077],
    "closure": [0.0003724, 0.0009601, 0.0003601, 0.0012634],
    "envPower": [0.0544046, 0.0132814, 0.0375931, 0.0371706],
    "envNear": [-0.068382, -0.0020449, 0.0717478, 0.0503396],
    "camPower": [0.0043372, 0.0010994, 0.0025851, 0.0219987],
    "camNear": [0.0064337, -0.0004857, 0.0024493, 0.0260168],
    "camDrift": [-0.0045417, 0.0019603, -0.0015143, -0.043979],
    "peak": [0.2146892, 0.3013399, 0.2504863, 0.315281],
    "mode": [3.8, 7.1999998, 7.5, 3.0],
}


def sample(index=slice(None)):
    return tuple(
        {k: np.array(v)[index] for k, v in source.items()}
        for source in (REFERENCE_A, REFERENCE_F)
    )


class SelectorTest(unittest.TestCase):
    def test_inputs(self):
        a, f = sample()
        self.assertEqual(set(a), set(sel.A))
        self.assertEqual(set(f), set(sel.F))
        self.assertEqual(sel.design(a, f).shape, (4, 64))
        with self.assertRaises(ValueError):
            sel.read(a, f, "inexistente")
        with self.assertRaises(ValueError):
            sel.read(a, dict(f, ok=np.zeros(3, bool)))
        with self.assertRaises(ValueError):
            sel.read(dict(a, v=np.ones(4)), f)

    def test_support(self):
        a, f = sample()
        ref = decision628.read(a, f, "629")
        timed = sel.read(a, f, "630T")
        combined = sel.read(a, f, "630S")
        np.testing.assert_array_equal(np.isfinite(timed), np.isfinite(ref))
        np.testing.assert_array_equal(np.isfinite(timed), [True, False, True, False])
        np.testing.assert_array_equal(np.isfinite(combined), [True, True, False, False])
        np.testing.assert_allclose(combined[:2], [3.67094, 7.19738], atol=0.001)
        self.assertLessEqual(np.nanmax(abs(ref - timed)), 0.220001)
        self.assertTrue(np.all((combined[:2] > 0) & (combined[:2] <= 8)))

    def test_independence(self):
        idx = np.arange(1031) % 4
        for mode in sel.MODES:
            single = np.array([sel.read(*sample([k]), mode)[0] for k in range(4)])
            a, f = sample(idx)
            # Campos que nunca pueden decidir la lectura.
            a.update(verdad=np.arange(len(idx)), id="no observable")
            f.update(joint=np.full(len(idx), np.inf), simple="no observable")
            np.testing.assert_allclose(
                sel.read(a, f, mode), single[idx], rtol=0, atol=1e-10, equal_nan=True
            )

    def test_quality(self):
        for mode in sel.MODES:
            for source, key in [(0, "v"), (1, "ok")]:
                rows = sample()
                rows[source][key][:] = False
                self.assertTrue(np.isnan(sel.read(*rows, mode)).all())
            for source, key in [(0, "clock"), (1, "remain"), (0, "s"), (1, "dt")]:
                for missing in [np.nan, np.inf, -np.inf]:
                    rows = sample()
                    rows[source][key][:] = missing
                    self.assertTrue(np.isnan(sel.read(*rows, mode)).all())

    def test_window(self):
        a, f = sample([0, 0, 0])
        original = np.array([8.0, 7.99, 0.05])
        with patch.object(sel, "estimate", return_value=(original, np.ones(3))):
            for mode in sel.MODES:
                t = sel._select(
                    a, f, original, np.ones(3), np.array([0.22, 0.02, -0.12]), mode
                )
                np.testing.assert_array_equal(t, original)

    def test_no_rescue_with_disagreement(self):
        a, f = sample([1])
        for source, key, value in [
            (0, "prior", -0.01),
            (1, "remain", 0.1),
            (1, "worst", 1.9),
            (0, "oldResidual", 0.12),
            (0, "predResidual", 0.12),
        ]:
            with self.subTest(key=key):
                a, f = sample([1])
                [a, f][source][key][0] = value
                t = sel._select(a, f, np.array([np.nan]), np.array([8.0]), 0, "630S")
                self.assertTrue(np.isnan(t[0]))

    def test_weights(self):
        meta = json.loads(sel.WEIGHTS.read_bytes())
        self.assertEqual(len(meta["redes"]), 4)
        self.assertEqual(len(meta["lectura"]["root"]), 140)
        self.assertEqual(len(meta["sesgo"]["root"]), 140)
        self.assertEqual(meta["ejemplos"], 25709)
        self.assertTrue(
            all(k.endswith(("618", "619", "620", "621")) for k in meta["series"])
        )


if __name__ == "__main__":
    unittest.main()

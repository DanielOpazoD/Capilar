"""Comprobar censura, signo y unidad de análisis del cotejo de color."""

import unittest

import numpy as np

from color287 import CLOSE, changes, contrasts, direction, metrics, summary, windows


class Color(unittest.TestCase):
    def test_straddling_window_excluded(self):
        for delay in (0, 1 / 30, -1 / 30):
            status, ids = windows(6.5, delay)
            self.assertEqual(status, "ok")
            self.assertEqual(len(set(ids.flat)), 6)
            end = CLOSE[ids] + delay
            self.assertLessEqual(end[0, -1], 6.5)
            self.assertGreaterEqual(end[1, 0] - 0.25, 6.5)
            self.assertAlmostEqual(end[1, 0] - end[0, -1], 0.5)
            self.assertAlmostEqual(end[2, -1] - end[1, 0], 0.75)

    def test_exact_boundary_has_no_gap(self):
        status, ids = windows(6.625, 0)
        self.assertEqual(status, "ok")
        self.assertAlmostEqual(CLOSE[ids[0, -1]], 6.625)
        self.assertAlmostEqual(CLOSE[ids[1, 0]], 6.875)

    def test_no_padding(self):
        self.assertEqual(windows(0.9, 0), ("insufficientBefore", None))
        self.assertEqual(windows(0.7, 0), ("insufficientBefore", None))
        self.assertEqual(windows(9.3, 0), ("insufficientAfter", None))
        self.assertEqual(windows(9.1, 0.4), ("insufficientAfter", None))
        self.assertEqual(summary([])["early"]["core"]["medianSignedByHand"], None)

    def test_sign_threshold_requires_both(self):
        self.assertEqual(direction([0.1, 1]), 0)
        self.assertEqual(direction([1, -2]), 0)
        self.assertEqual(direction([0.11, 1]), 1)
        self.assertEqual(direction([-0.11, -1]), -1)

    def test_independent_regions_and_rest(self):
        raw = np.zeros((2, 39, 150, 4), dtype=np.uint8)
        raw[0, 0] = 200
        raw[0, 1:, :127, 0] = 8
        raw[0, 1:, :13, 1] = 12
        raw[1, 1:, 135:, 1] = 3
        raw[1, 1:, 127:135, 1] = 250
        rgb = np.zeros((2, 38, 13, 3))
        rgb[1, ..., 1] = 6
        result = contrasts(raw, rgb)
        for k, expected in {
            "core": -4,
            "tissue": 8,
            "shaft": 3,
            "tissueMinusShaft": 5,
            "diffuse": 6,
        }.items():
            np.testing.assert_array_equal(result[k], np.full(38, expected))

    def test_changes_preserve_direction_and_pairing(self):
        def row(seed, start, finish):
            return {
                "seed": seed,
                "before": {"tissue": [start] * 2},
                "early": {"tissue": [0] * 2},
                "late": {"tissue": [finish] * 2},
            }

        tally = changes([row(1, -1, 2), row(1, -3, 2), row(2, 4, 2)], "tissue")
        self.assertEqual(tally["directions"], {"-1,0,1": 2, "1,0,1": 1})
        self.assertEqual(tally["handsIncreasing"], 1)
        self.assertEqual(tally["handsDecreasing"], 1)
        self.assertEqual(tally["medianLateMinusBefore"], 1)

    def test_each_hand_has_equal_weight_in_median(self):
        def row(seed, value, latent):
            return {
                "seed": seed,
                "late": {"tissue": [value] * 2, "diffuse": [latent] * 2},
            }

        rows = [row(1, 3, 1)] * 4 + [row(2, -1, 1), row(3, 1, 0)]
        out = metrics(rows, "late", "tissue")
        self.assertEqual(out["medianSignedByHand"], 1)
        self.assertEqual(out["sameAsDiffuse"], 4)
        self.assertEqual(out["oppositeToDiffuse"], 1)
        self.assertEqual(out["onlyObserved"], 1)


if __name__ == "__main__":
    unittest.main()

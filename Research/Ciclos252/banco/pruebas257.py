"""Pruebas del reloj, ubicación y tratamiento de igualdad y censura en gemelos."""

import unittest

import numpy as np

from gemelos257 import compare_at, first_pixel, sustained, window_stats
from pixeles257 import measure


class Divergencia(unittest.TestCase):
    def setUp(self):
        self.a = np.zeros((39, 150, 4), dtype="e")
        self.b = self.a.copy()
        self.atlas = np.zeros((38, 192), dtype="f")
        self.features = np.zeros((38, 92), dtype="f")

    def stats(self, offset=0):
        return window_stats(
            self.a, self.b, self.atlas, self.atlas, self.features, self.features, offset
        )

    def test_image_location_in_native_coordinates(self):
        im = np.zeros((17, 13, 3), dtype=np.uint8)
        self.assertIsNone(measure(im, im))
        other = im.copy()
        other[2, 10, 0] = 200
        other[8, 1, 1] = 3
        result = measure(im, other)
        self.assertEqual(result["changedPixels"], 2)
        self.assertEqual(
            (
                result["imageX"],
                result["imageY"],
                result["imageChannel"],
                result["imageDelta"],
            ),
            (10, 2, "B", -200),
        )

    def test_regions_can_diverge_independently(self):
        self.a[0, 0, 3] = 1
        self.a[1, 130, 0] = 1
        self.b[2, 142, 0] = 1
        self.b[3, 64, 1] = 2
        self.b[3, 65, 2] = 1
        self.a[4, 8, 0] = 1
        stats = self.stats(0.125)
        self.assertFalse(stats["restEqual"])
        self.assertEqual(
            (
                stats["haloSeconds"],
                stats["shaftSeconds"],
                stats["tissueSeconds"],
                stats["coreSeconds"],
            ),
            (0.75, 1.0, 1.25, 1.50),
        )
        self.assertEqual(
            (
                stats["point"],
                stats["changedPoints"],
                stats["channel"],
                stats["deltaRGB"],
            ),
            (64, 2, "G", -2),
        )
        self.assertIsNone(stats["qualitySeconds"])

    def test_equal_profile(self):
        r = self.stats()
        self.assertTrue(r["restEqual"])
        for k in [
            "tissueSeconds",
            "qualitySeconds",
            "featuresSeconds",
            "persistent01Seconds",
            "atlasSeconds",
        ]:
            self.assertIsNone(r[k])

    def test_window_cut_is_inclusive_and_right_censored(self):
        rows = [
            {"t90": 7.0, "value": 7.5},
            {"t90": 7.0, "value": None},
            {"t90": 9.8, "value": None},
        ]
        self.assertEqual(
            compare_at(rows, "value", 0.5, lambda _: 10.0),
            {"comparable": 2, "stillEqual": 1},
        )
        self.assertEqual(
            compare_at(rows, "value", 0.0, lambda _: 10.0),
            {"comparable": 3, "stillEqual": 3},
        )

    def test_sustained_needs_two_consistent_windows_above_threshold(self):
        self.assertIsNone(sustained(np.array([1.0, 2.0, -2.0, 1.0]), 1.0))
        self.assertEqual(sustained(np.array([1.0, 2.0, -2.0, -2.0]), 1.0), 3)

    def test_read_correct_intervention(self):
        b = {"index82": 5, "fork": 99}
        audit = {
            "protectedFrames": {"perfusion": 99},
            "firstDifference": {"perfusion": [102, 103, 115, 116]},
        }
        self.assertEqual(first_pixel("estres", b, audit), 115)
        b["fork"] = 100
        with self.assertRaises(AssertionError):
            first_pixel("estres", b, audit)


if __name__ == "__main__":
    unittest.main()

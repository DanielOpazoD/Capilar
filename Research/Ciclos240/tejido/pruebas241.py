"""Controles del mapa sobre patrones de entrada artificiales."""

import unittest

import cv2 as cv
import numpy as np

from mapa241 import GROUPS, Map241

cv.setNumThreads(1)


class Tests(unittest.TestCase):
    def setUp(self):
        texture = np.random.default_rng(970).normal(0, 10, (230, 132, 1))
        self.ref = np.rint([111, 142, 199] + texture).astype("u1")
        self.reader = Map241(self.ref, [66, 65], [0, 22])

    def test_identity(self):
        x = self.reader.read(self.ref)
        self.assertEqual(len(x.xy), 68)
        self.assertEqual(x.valid[GROUPS["mapa"]].sum(), 25)
        self.assertAlmostEqual(x.summary("mapa"), 0.0, places=5)
        self.assertEqual(x.signal("mapa")[0], "directa")

    def test_rotation(self):
        rotation = cv.getRotationMatrix2D((66, 65), 6.0, 1.0)
        rotation[:, 2] += [2.0, 4.0]
        source = cv.warpAffine(self.ref, rotation, (132, 230))
        x = self.reader.read(source)
        target = self.reader.xy @ rotation[:, :2].T + rotation[:, 2]
        m = x.valid[:38]
        self.assertGreater(m.sum(), 26)
        self.assertLess(np.median(np.linalg.norm((x.xy - target)[:38][m], axis=1)), 0.9)

    def test_saturation_green(self):
        a = self.ref.copy()
        a[:, :, 1] = 254
        self.assertFalse(self.reader.read(a).valid.any())

    def test_saturation_red(self):
        a = self.ref.copy()
        a[:, :, 2] = 255
        x = self.reader.read(a)
        self.assertTrue(x.red_clipped.all())
        self.assertEqual(x.summary("mapa"), 0.0)

    def test_empty(self):
        out = self.reader.read(np.full_like(self.ref, 143))
        self.assertFalse(out.valid.any())
        self.assertIsNone(out.summary("mapa"))
        self.assertEqual(out.signal("mapa"), (None, None))

    def test_color(self):
        image = self.ref.copy()
        image[:, :, 1] = np.rint(image[:, :, 1] * 1.045)
        out = self.reader.read(image)
        self.assertAlmostEqual(out.summary("mapa"), 2.2 * np.log(1.045), delta=0.01)
        self.assertAlmostEqual(out.summary("lejos"), out.summary("mapa"), delta=0.01)

    def test_input(self):
        with self.assertRaises(ValueError):
            Map241(self.ref, [0, 0], [1, 1])
        with self.assertRaises(ValueError):
            Map241(self.ref, [np.nan, 0], [0, 22])
        with self.assertRaises(ValueError):
            self.reader.read(self.ref[:30])

    def test_order(self):
        different = self.ref.copy()
        different[:, :, 1] += 5
        earlier = self.reader.read(different)
        self.reader.read(self.ref[::-1])
        later = self.reader.read(different)
        np.testing.assert_array_equal(earlier.valid, later.valid)
        np.testing.assert_allclose(earlier.green, later.green)


if __name__ == "__main__":
    unittest.main()

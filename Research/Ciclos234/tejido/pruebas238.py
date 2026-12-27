"""Pruebas del registro y los controles con patrones de textura artificial."""

import unittest

import cv2 as cv
import numpy as np
from fuentes230 import ANCHORS, GRID

from contraste238 import locked, probe
from medir238 import read
from registro238 import Register, supported

cv.setNumThreads(1)


class Causal(unittest.TestCase):
    def setUp(self):
        noise = np.random.default_rng(16).normal(0, 9, (*GRID.shape[:2], 1))
        self.img = np.clip(np.rint([110, 147, 181] + noise), 0, 255).astype("u1")
        self.reader = Register(self.img, ANCHORS)

    def test_support(self):
        self.assertFalse(supported(ANCHORS, np.array([1, 1, 0, 0, 0] + [1] * 8, bool)))
        self.assertFalse(supported(ANCHORS, np.array([1] * 5 + [0] * 8, bool)))
        self.assertFalse(supported(None, np.ones(13, bool)))

    def test_identity(self):
        for pts, color in read(self.reader, self.img):
            np.testing.assert_allclose(pts, ANCHORS, atol=0.05)
            np.testing.assert_allclose(color, 0.0, atol=0.001)

    def test_memory_breaks_on_uniform(self):
        read(self.reader, self.img)
        read(self.reader, self.img)
        self.assertTrue(self.reader.prior)
        result = read(self.reader, np.full_like(self.img, 125))
        self.assertTrue(all(c is None for p, c in result))
        self.assertFalse(self.reader.prior)

    def test_balance(self):
        wb = np.array([1.0, 1.028, 0.987])
        image = np.rint(self.img * wb).astype("u1")
        raw, corr = self.reader.color(image, ANCHORS, np.ones(13, bool))
        self.assertGreater(raw, 0.03)
        self.assertLess(abs(corr), 0.01)

    def test_locked_branch_retains_global_drift(self):
        wb = np.array([1.0, 1.021, 1.0])
        image = np.rint(self.img * wb).astype("u1")
        self.assertGreater(locked(self.reader, image, ANCHORS), 0.03)
        _, corrected = self.reader.color(image, ANCHORS, np.ones(13, bool))
        self.assertLess(abs(corrected), 0.01)

    def test_extent(self):
        d = probe(np.stack([self.img] * 7))
        np.testing.assert_array_equal(d[:, 0, 2], d[:, 0, 3])
        self.assertGreater(np.min(d[:, 0, 1, 3]), 0.025)
        self.assertGreater(np.min(d[:, 0, 1, 2]), 0.025)
        self.assertLess(np.max(abs(d[:, 0, 1, 1])), 0.01)

    def test_wrong_skin(self):
        read(self.reader, self.img)
        result = read(self.reader, self.img[::-1].copy())
        self.assertTrue(all(c is None for p, c in result))


if __name__ == "__main__":
    unittest.main()

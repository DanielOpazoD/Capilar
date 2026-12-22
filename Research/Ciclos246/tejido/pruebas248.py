"""Pruebas de estructura y límites de 248 con imágenes artificiales."""

import unittest

import cv2 as cv
import numpy as np

from cuadrantes248 import CORE, QUADS, Reader248
from fuentes248 import side
from puente248 import Neighbor, advance

cv.setNumThreads(1)


class Checks(unittest.TestCase):
    def setUp(self):
        n = np.random.default_rng(5029).normal(0, 8, (220, 108, 1))
        self.img = np.rint(np.array([117, 139, 181]) + n).astype("u1")
        self.reader = Reader248(self.img, [54, 68], [0, 22])

    def test_support_shape(self):
        self.assertEqual(CORE.sum(), 9)
        self.assertTrue(np.all(QUADS.sum(1) == 4))
        self.assertTrue(np.all(QUADS.sum(0) <= 1))
        self.assertFalse(QUADS[:, 12].any())

    def test_identity(self):
        x = self.reader.read(self.img)
        self.assertTrue(x.admitted.all())
        self.assertTrue(x.center)
        self.assertTrue(np.all(x.counts == 4))
        for i in range(4):
            self.assertAlmostEqual(x.signal(i), 0, places=6)
            self.assertAlmostEqual(x.signal(i, "verdeAzul"), 0, places=6)

    def test_uniform(self):
        x = self.reader.read(np.full_like(self.img, 127))
        self.assertFalse(x.admitted.any())
        self.assertIsNone(x.signal(3))

    def test_other(self):
        x = self.reader.read(self.img[:, ::-1].copy())
        self.assertFalse(x.admitted.any())

    def test_center(self):
        img = self.img.copy()
        cv.circle(img, (54, 68), 7, (190, 126, 76), -1)
        x = self.reader.read(img)
        self.assertFalse(x.admitted[2:].any())

    def test_translation(self):
        x = self.reader.read(np.roll(self.img, (4, 3), axis=(0, 1)))
        self.assertTrue(x.admitted[3])
        np.testing.assert_allclose(
            x.xy[x.masks[3]], self.reader.xy[x.masks[3]] + [3, 4], atol=0.15
        )

    def test_side(self):
        poses = {
            f"a-{i}": np.array([[i / 8, 0.12], [i / 8, 0.22]]) for i in range(2, 6)
        }
        self.assertEqual(side(poses, "a"), 1)
        for p in poses.values():
            p[:, 0] = 1 - p[:, 0]
        self.assertEqual(side(poses, "a"), -1)
        del poses["a-4"]
        self.assertIsNone(side(poses, "a"))

    def test_neighbors(self):
        reader = Neighbor(self.img, [54, 68], [0, 22])
        a = reader.observe(self.img)
        v, used, link = advance(a)
        self.assertFalse(used)
        self.assertIsNotNone(link)
        v, used, link = advance(reader.observe(np.zeros_like(self.img)), link)
        self.assertIsNone(v)
        self.assertIsNone(link)

    def test_determinism(self):
        x = self.reader.read(self.img)
        self.reader.read(self.img[::-1].copy())
        y = self.reader.read(self.img)
        np.testing.assert_array_equal(x.admitted, y.admitted)
        np.testing.assert_allclose(x.corr, y.corr)


if __name__ == "__main__":
    unittest.main()

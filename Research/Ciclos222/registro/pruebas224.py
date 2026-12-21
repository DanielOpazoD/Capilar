"""Pruebas mecánicas sin acceso a las imágenes que se usaron para evaluar."""

import unittest

import cv2 as cv
import numpy as np

from escenas224 import N, draw, shape
from evaluar224 import score, transcode
from superficie224 import METHODS, Tracker, regress

cv.setNumThreads(1)


class Registro(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.center = np.array([48, 48], "f")

        def circle(r, n):
            phi = np.arange(n) * 2 * np.pi / n
            return cls.center + np.column_stack([r * np.cos(phi), r * np.sin(phi)])

        cls.p = np.vstack([cls.center, circle(5, 4), circle(12, 8)]).astype("f")
        cls.img = np.random.default_rng(2813).integers(65, 171, (96, 96, 3), dtype="u1")

    def test_input(self):
        for wrong in [self.p[:-1], self.p * 0, self.p * np.nan]:
            with self.assertRaises(ValueError):
                Tracker(self.img, wrong)

    def test_flat(self):
        image = np.full_like(self.img, 130)
        self.assertFalse(Tracker(image, self.p).read(image)[0])
        self.assertFalse(Tracker(self.img, self.p).read(image)[0])

    def test_static(self):
        t = Tracker(self.img, self.p)
        a, _, _ = t.read(self.img)
        for k in METHODS:
            np.testing.assert_allclose(a[k], self.p, atol=1e-3)

    def test_translation(self):
        target = cv.warpAffine(
            self.img, np.array([[1.0, 0.0, 3.0], [0.0, 1.0, -2.0]]), (96, 96)
        )
        a, _, _ = Tracker(self.img, self.p).read(target)
        for k in METHODS:
            np.testing.assert_allclose(a[k], self.p + [3, -2], atol=0.15)

    def test_return(self):
        for case in ("traslacion", "giro", "presion", "destello", "foco", "luz"):
            np.testing.assert_allclose(
                shape(self.center, 12, 72, N, case)(self.p), self.p, atol=1.0e-4
            )
        delta = shape(self.center, 12, 72, N, "deriva")(self.p) - self.p
        self.assertGreater(np.linalg.norm(delta[0]), 1)
        np.testing.assert_allclose(delta - delta[0], 0, atol=1.0e-4)

    def test_order(self):
        t = Tracker(self.img, self.p)
        frame = cv.warpAffine(
            self.img, np.array([[1.0, 0.0, 3.0], [0.0, 1.0, -2.0]]), (96, 96)
        )
        a = t.read(frame)[0]
        hidden, _ = draw(self.img, self.p, 21, "oculto", 4)
        self.assertFalse(t.read(hidden)[0])
        b = t.read(frame)[0]
        self.assertEqual(len(a), 4)
        for k in METHODS:
            np.testing.assert_allclose(a[k], b[k])

    def test_robust(self):
        u = np.random.default_rng(11).uniform(-1, 1, (91, 2))
        d = np.column_stack((1 + u[:, 0], 3 - u[:, 1]))
        d[:5, :] = [-5, 4]
        estimate = regress(u, d, np.ones(len(u)), np.zeros((1, 2)), "elastica")
        np.testing.assert_allclose(estimate, [[1, 3]], atol=0.03)

    def test_hidden_labels(self):
        series = np.asarray([[self.img, self.img]])
        truth = self.p[None, None]
        previous = score(series, self.p, truth, "test")[0]
        altered = score(series, self.p, truth + [3, 4], "test")[0]
        self.assertEqual(previous[:5], altered[:5])
        np.testing.assert_allclose(previous[5:], [0] * 6, atol=0.001)
        np.testing.assert_allclose(altered[5:], [5] * 6, atol=0.001)

    def test_codec(self):
        frames = np.broadcast_to(self.img, (1, N + 1, *self.img.shape))
        self.assertEqual(transcode(frames).shape, frames.shape)


if __name__ == "__main__":
    unittest.main()
